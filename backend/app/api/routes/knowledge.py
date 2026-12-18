"""Knowledge / RAG chatbot routes."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, AsyncIterator, Optional

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from app.ai.factory import get_knowledge_llm
from app.core.config import settings
from app.core.errors import NotFoundError, ValidationError
from app.core.logging import logger
from app.core.security import CurrentUser, get_current_user, require_role
from app.rag import chat_store
from app.rag.chat import (
    _GREETING_REPLY,
    answer_from_context,
    is_greeting,
    retrieve_for_question,
    stream_answer_tokens,
)
from app.rag.citations import search_knowledge
from app.rag.ingestion import delete_document, ingest_document
from app.rag.retriever import get_retriever

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    top_k: Optional[int] = None
    stream: bool = True


class SessionCreate(BaseModel):
    title: str = "New chat"


def _knowledge_dir() -> Path:
    path = Path(settings.LOCAL_STORAGE_PATH) / "knowledge"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _safe_filename(name: str) -> str:
    base = Path(name).name
    cleaned = re.sub(r"[^\w.\-]+", "_", base).strip("._")
    if not cleaned:
        raise ValidationError("Invalid filename.")
    ext = Path(cleaned).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            f"Unsupported format: {ext or '(none)'}. Use PDF, DOCX, TXT, or MD."
        )
    return cleaned


@router.get("/status")
async def knowledge_status(user: CurrentUser = Depends(get_current_user)):
    provider_name = (settings.KNOWLEDGE_LLM_PROVIDER or "groq").lower()
    model = settings.KNOWLEDGE_LLM_MODEL
    llm_ok = False
    detail = ""
    try:
        provider = get_knowledge_llm()
        health = await provider.health_check()
        llm_ok = health.get("status") == "healthy"
        detail = health.get("error") or ""
        model = getattr(provider, "model", model)
    except Exception as e:
        detail = str(e)

    retriever = get_retriever(force_reload=False)
    if not retriever.is_loaded:
        retriever.load_index()
    return {
        "provider": provider_name,
        "model": model,
        "llm_ok": llm_ok,
        "detail": detail[:200] if detail else "",
        "extractive_fallback": settings.KNOWLEDGE_EXTRACTIVE_FALLBACK,
        "index_chunks": len(retriever.chunks),
    }


@router.get("/documents")
async def list_documents(user: CurrentUser = Depends(get_current_user)):
    storage = Path(settings.LOCAL_STORAGE_PATH) / "rag_index"
    if not storage.exists():
        return {"documents": [], "count": 0}

    docs = []
    for f in storage.glob("*_chunks.json"):
        with open(f, encoding="utf-8") as fh:
            data = json.load(fh)
            meta = data.get("metadata", {})
            docs.append({
                "filename": meta.get("filename", f.stem),
                "chunks": meta.get("total_chunks", 0),
                "words": meta.get("total_words", 0),
            })
    docs.sort(key=lambda d: d["filename"])
    return {"documents": docs, "count": len(docs)}


@router.delete("/documents/{filename}")
async def remove_document(
    filename: str,
    user: CurrentUser = Depends(require_role("coordinator", "ngo")),
):
    safe = Path(filename).name
    result = delete_document(safe)
    if result.get("status") != "success":
        raise NotFoundError(result.get("message", "Document not found"))
    get_retriever(force_reload=True)
    return {"ok": True, "filename": safe, "message": "Document deleted and index refreshed."}


@router.get("/files/{filename}")
async def get_document_file(
    filename: str,
    user: CurrentUser = Depends(get_current_user),
):
    """Serve an uploaded knowledge file (for inline PDF page links)."""
    safe = Path(filename).name
    path = _knowledge_dir() / safe
    if not path.is_file():
        raise NotFoundError(f"Document not found: {safe}")
    ext = path.suffix.lower()
    media = {
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".md": "text/markdown",
        ".txt": "text/plain",
    }.get(ext, "application/octet-stream")
    return FileResponse(path, media_type=media, filename=safe)


@router.post("/search")
async def search(
    body: SearchRequest,
    user: CurrentUser = Depends(get_current_user),
):
    return await search_knowledge(body.query, body.top_k)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user: CurrentUser = Depends(require_role("coordinator", "ngo")),
):
    """Upload PDF/DOCX/TXT/MD → ingest → refresh BM25."""
    if not file.filename:
        raise ValidationError("Filename is required.")

    safe_name = _safe_filename(file.filename)
    raw = await file.read()
    if not raw:
        raise ValidationError("Uploaded file is empty.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ValidationError("File too large (max 10 MB).")

    dest = _knowledge_dir() / safe_name
    replaced = dest.exists()
    dest.write_bytes(raw)

    result = ingest_document(str(dest))
    if result.get("status") != "success":
        raise ValidationError(result.get("message", "Ingestion failed."))

    retriever = get_retriever(force_reload=True)

    return {
        "ok": True,
        "filename": safe_name,
        "replaced": replaced,
        "chunks_created": result.get("chunks_created", 0),
        "metadata": result.get("metadata", {}),
        "index_chunks": len(retriever.chunks),
        "message": (
            "Document replaced and knowledge index refreshed."
            if replaced
            else "Document ingested and knowledge index refreshed."
        ),
    }


# ── Chat sessions ──────────────────────────────────────────────────────────


@router.post("/sessions")
async def create_chat_session(
    body: SessionCreate = SessionCreate(),
    user: CurrentUser = Depends(get_current_user),
):
    session = chat_store.create_session(user.user_id, title=body.title or "New chat")
    return session


@router.get("/sessions")
async def list_chat_sessions(user: CurrentUser = Depends(get_current_user)):
    sessions = chat_store.list_sessions(user.user_id)
    return {"sessions": sessions, "count": len(sessions)}


@router.get("/sessions/{session_id}/messages")
async def get_chat_messages(
    session_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    session = chat_store.get_session(session_id, user.user_id)
    if not session:
        raise NotFoundError("Chat session not found")
    messages = chat_store.list_messages(session_id)
    return {"session": session, "messages": messages}


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    ok = chat_store.delete_session(session_id, user.user_id)
    if not ok:
        raise NotFoundError("Chat session not found")
    return {"ok": True}


@router.post("/sessions/{session_id}/chat")
async def chat(
    session_id: str,
    body: ChatRequest,
    user: CurrentUser = Depends(get_current_user),
):
    session = chat_store.get_session(session_id, user.user_id)
    if not session:
        raise NotFoundError("Chat session not found")

    message = body.message.strip()
    if not message:
        raise ValidationError("Message is required.")

    prior = chat_store.list_messages(session_id)
    history = [{"role": m["role"], "content": m["content"]} for m in prior]
    is_first = len(prior) == 0

    chat_store.add_message(session_id, "user", message)
    if is_first:
        chat_store.touch_session_title(session_id, message)

    # Friendly opener — don't run RAG on "hi"/"hello"
    if is_greeting(message):
        chat_store.add_message(session_id, "assistant", _GREETING_REPLY, citations=[], mode="greeting")
        if not body.stream:
            return {
                "answer": _GREETING_REPLY,
                "citations": [],
                "chunks_searched": 0,
                "mode": "greeting",
                "session_id": session_id,
                "rewritten_query": message,
            }

        async def greet_gen() -> AsyncIterator[str]:
            yield _sse({"type": "meta", "rewritten_query": message, "citations": []})
            yield _sse({"type": "token", "text": _GREETING_REPLY})
            yield _sse({"type": "done", "mode": "greeting", "citations": [], "chunks_searched": 0})

        return StreamingResponse(
            greet_gen(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    search_q, results, citations = await retrieve_for_question(
        message, history=history, top_k=body.top_k
    )

    if not body.stream:
        result = await answer_from_context(message, results)
        chat_store.add_message(
            session_id,
            "assistant",
            result["answer"],
            citations=result.get("citations") or citations,
            mode=result.get("mode"),
        )
        return {
            **result,
            "session_id": session_id,
            "rewritten_query": search_q,
        }

    async def event_gen() -> AsyncIterator[str]:
        full: list[str] = []
        mode = "llm"
        try:
            yield _sse({"type": "meta", "rewritten_query": search_q, "citations": citations})
            async for token in stream_answer_tokens(message, results):
                full.append(token)
                yield _sse({"type": "token", "text": token})
            answer = "".join(full)
            if not results:
                mode = "refuse"
            elif answer.startswith("**Summary:** Model unavailable"):
                mode = "extractive"
            chat_store.add_message(
                session_id,
                "assistant",
                answer,
                citations=citations,
                mode=mode,
            )
            yield _sse({
                "type": "done",
                "mode": mode,
                "citations": citations,
                "chunks_searched": len(results),
            })
        except Exception as e:
            logger.error(f"Knowledge chat stream error: {e}")
            fallback = await answer_from_context(message, results)
            chat_store.add_message(
                session_id,
                "assistant",
                fallback["answer"],
                citations=fallback.get("citations") or citations,
                mode=fallback.get("mode"),
            )
            yield _sse({"type": "token", "text": fallback["answer"]})
            yield _sse({
                "type": "done",
                "mode": fallback.get("mode"),
                "citations": fallback.get("citations") or citations,
                "chunks_searched": len(results),
            })

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


def _sse(payload: dict[str, Any]) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
