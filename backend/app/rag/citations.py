"""Citation generation for RAG responses."""
from __future__ import annotations

from typing import Any, Dict, List

from app.ai.factory import get_llm_provider
from app.ai.prompts import RAG_SYSTEM_PROMPT, RAG_USER_TEMPLATE
from app.core.logging import logger
from app.rag.retriever import get_retriever


async def search_knowledge(query: str, top_k: int = 5) -> Dict[str, Any]:
    retriever = get_retriever()
    results = retriever.retrieve(query, top_k=top_k)

    if not results:
        return {
            "answer": "No relevant documents found in the knowledge base.",
            "citations": [],
            "chunks_searched": 0,
        }

    context_parts = []
    citations = []
    for i, chunk in enumerate(results):
        source = chunk.get("source", "unknown")
        page = chunk.get("page_number", "?")
        context_parts.append(f"[Passage {i+1} - Source: {source}, Page {page}]\n{chunk['text']}")
        citations.append({
            "source": source,
            "page": page,
            "relevance": round(chunk.get("relevance_score", 0), 3),
            "excerpt": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
        })

    context = "\n\n".join(context_parts)

    try:
        provider = get_llm_provider()
        prompt = RAG_USER_TEMPLATE.format(context=context, question=query)
        response = await provider.generate(
            prompt=prompt,
            system=RAG_SYSTEM_PROMPT,
            temperature=0.2,
            max_tokens=2048,
        )

        if response.success:
            return {
                "answer": response.text,
                "citations": citations,
                "chunks_searched": len(results),
            }
    except Exception as e:
        logger.error(f"RAG generation error: {e}")

    return {
        "answer": f"Found {len(results)} relevant passages but could not generate a response. Please review the citations directly.",
        "citations": citations,
        "chunks_searched": len(results),
    }
