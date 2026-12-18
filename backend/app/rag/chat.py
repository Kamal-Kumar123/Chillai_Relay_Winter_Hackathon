"""Knowledge chatbot orchestration: rewrite → BM25 → grounded answer / extractive fallback."""
from __future__ import annotations

import re
from typing import Any, AsyncIterator, Dict, List, Optional, Tuple

from app.ai.factory import get_knowledge_llm
from app.ai.prompts import (
    RAG_QUERY_REWRITE_PROMPT,
    RAG_SYSTEM_PROMPT,
    RAG_USER_TEMPLATE,
)
from app.core.config import settings
from app.core.logging import logger
from app.rag.retriever import get_retriever

_GREETING_RE = re.compile(
    r"^\s*(hi+|hii+|hello|hey|namaste|hola|good\s+(morning|afternoon|evening)|yo+)\s*[!.?]*\s*$",
    re.IGNORECASE,
)

_GREETING_REPLY = (
    "**Hi!** I'm the Chillai Relay knowledge assistant.\n\n"
    "Ask me about winter relief guidelines — for example:\n"
    "- Shelter kit contents / blankets\n"
    "- Minimum standards for winter shelter\n"
    "- Who to prioritize in extreme cold\n\n"
    "You can ask in English, Hindi, or Hinglish."
)


def _build_citations(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    citations = []
    for chunk in results:
        text = chunk.get("text") or ""
        citations.append({
            "source": chunk.get("source", "unknown"),
            "page": chunk.get("page_number", "?"),
            "relevance": round(float(chunk.get("relevance_score", 0) or 0), 3),
            "excerpt": text[:200] + ("..." if len(text) > 200 else text),
        })
    return citations


def _context_from_results(results: List[Dict[str, Any]]) -> str:
    parts = []
    for i, chunk in enumerate(results):
        source = chunk.get("source", "unknown")
        page = chunk.get("page_number", "?")
        parts.append(
            f"[Passage {i + 1} - Source: {source}, Page {page}]\n{chunk['text']}"
        )
    return "\n\n".join(parts)


def extractive_answer(question: str, results: List[Dict[str, Any]]) -> str:
    """Template answer from retrieved passages when Groq is unavailable."""
    if not results:
        return (
            "I do not have enough information in the knowledge base to answer that. "
            "Please upload a relevant guideline or rephrase the question."
        )
    lines = [
        f"**Summary:** Model unavailable — showing the most relevant sources for: *{question.strip()}*",
        "",
        "## Sources",
    ]
    for i, chunk in enumerate(results[:5], start=1):
        source = chunk.get("source", "unknown")
        page = chunk.get("page_number", "?")
        excerpt = (chunk.get("text") or "").strip().replace("\n", " ")
        if len(excerpt) > 280:
            excerpt = excerpt[:280] + "…"
        lines.append(f"{i}. {excerpt} [Source: {source}, page {page}]")
    lines.extend([
        "",
        "## Key takeaways",
        "- Open the cited pages for full guidance.",
        "- Retry chat after the AI provider recovers for a synthesized answer.",
        "- Upload more docs if these passages look unrelated.",
    ])
    return "\n".join(lines)


async def rewrite_query(
    question: str,
    history: List[Dict[str, str]],
) -> str:
    """Turn follow-ups into a standalone retrieval query. Falls back to raw question."""
    if not history:
        return question.strip()
    try:
        provider = get_knowledge_llm()
        hist_lines = []
        for m in history[-6:]:
            hist_lines.append(f"{m.get('role', 'user')}: {m.get('content', '')[:500]}")
        prompt = (
            f"Conversation:\n" + "\n".join(hist_lines)
            + f"\n\nLatest user message: {question}\n\nStandalone search query:"
        )
        resp = await provider.generate(
            prompt=prompt,
            system=RAG_QUERY_REWRITE_PROMPT,
            temperature=0.0,
            max_tokens=128,
        )
        if resp.success and resp.text.strip():
            return resp.text.strip().strip('"').split("\n")[0][:500]
    except Exception as e:
        logger.warning(f"Knowledge query rewrite skipped: {e}")
    return question.strip()


def is_greeting(question: str) -> bool:
    return bool(_GREETING_RE.match((question or "").strip()))


async def retrieve_for_question(
    question: str,
    history: Optional[List[Dict[str, str]]] = None,
    top_k: Optional[int] = None,
) -> Tuple[str, List[Dict[str, Any]], List[Dict[str, Any]]]:
    history = history or []
    if is_greeting(question):
        return question.strip(), [], []
    search_q = await rewrite_query(question, history)
    k = top_k or settings.RAG_TOP_K
    results = get_retriever().retrieve(search_q, top_k=k)
    return search_q, results, _build_citations(results)


async def answer_from_context(
    question: str,
    results: List[Dict[str, Any]],
) -> Dict[str, Any]:
    citations = _build_citations(results)
    if not results:
        return {
            "answer": (
                "I do not have enough information in the knowledge base to answer that. "
                "Please upload a relevant guideline or rephrase the question."
            ),
            "citations": [],
            "chunks_searched": 0,
            "mode": "refuse",
        }

    context = _context_from_results(results)
    try:
        provider = get_knowledge_llm()
        prompt = RAG_USER_TEMPLATE.format(context=context, question=question)
        resp = await provider.generate(
            prompt=prompt,
            system=RAG_SYSTEM_PROMPT,
            temperature=0.2,
            max_tokens=settings.KNOWLEDGE_MAX_OUTPUT_TOKENS,
        )
        if resp.success and resp.text.strip():
            return {
                "answer": resp.text.strip(),
                "citations": citations,
                "chunks_searched": len(results),
                "mode": "llm",
            }
        err = resp.error or "empty response"
        raise RuntimeError(err)
    except Exception as e:
        logger.warning(f"Knowledge LLM failed, extractive fallback: {e}")
        if not settings.KNOWLEDGE_EXTRACTIVE_FALLBACK:
            return {
                "answer": "The knowledge model is temporarily unavailable. Please try again.",
                "citations": citations,
                "chunks_searched": len(results),
                "mode": "error",
            }
        return {
            "answer": extractive_answer(question, results),
            "citations": citations,
            "chunks_searched": len(results),
            "mode": "extractive",
        }


async def stream_answer_tokens(
    question: str,
    results: List[Dict[str, Any]],
) -> AsyncIterator[str]:
    """Yield answer text chunks (LLM stream or one-shot extractive/refuse)."""
    if not results:
        yield (
            "I do not have enough information in the knowledge base to answer that. "
            "Please upload a relevant guideline or rephrase the question."
        )
        return

    context = _context_from_results(results)
    try:
        provider = get_knowledge_llm()
        stream_fn = getattr(provider, "generate_stream", None)
        prompt = RAG_USER_TEMPLATE.format(context=context, question=question)
        if stream_fn is not None:
            async for token in stream_fn(
                prompt=prompt,
                system=RAG_SYSTEM_PROMPT,
                temperature=0.2,
                max_tokens=settings.KNOWLEDGE_MAX_OUTPUT_TOKENS,
            ):
                yield token
            return
        resp = await provider.generate(
            prompt=prompt,
            system=RAG_SYSTEM_PROMPT,
            temperature=0.2,
            max_tokens=settings.KNOWLEDGE_MAX_OUTPUT_TOKENS,
        )
        if resp.success and resp.text.strip():
            yield resp.text.strip()
            return
        raise RuntimeError(resp.error or "empty response")
    except Exception as e:
        logger.warning(f"Knowledge stream failed, extractive fallback: {e}")
        if settings.KNOWLEDGE_EXTRACTIVE_FALLBACK:
            yield extractive_answer(question, results)
        else:
            yield "The knowledge model is temporarily unavailable. Please try again."
