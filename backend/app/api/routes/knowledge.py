"""Knowledge / RAG routes."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.core.config import settings
from app.core.errors import NotFoundError, ValidationError
from app.core.security import CurrentUser, get_current_user, require_role
from app.rag.citations import search_knowledge
from app.rag.ingestion import ingest_document
from app.rag.retriever import get_retriever

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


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
        raise ValidationError(f"Unsupported format: {ext or '(none)'}. Use PDF, TXT, or MD.")
    return cleaned


@router.get("/documents")
async def list_documents(user: CurrentUser = Depends(get_current_user)):
    storage = Path(settings.LOCAL_STORAGE_PATH) / "rag_index"
    if not storage.exists():
        return {"documents": [], "count": 0}

    docs = []
    for f in storage.glob("*_chunks.json"):
        import json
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
    media = "application/pdf" if path.suffix.lower() == ".pdf" else "text/plain"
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
    """Upload PDF/TXT/MD → save under data/knowledge → ingest → refresh BM25."""
    if not file.filename:
        raise ValidationError("Filename is required.")

    safe_name = _safe_filename(file.filename)
    raw = await file.read()
    if not raw:
        raise ValidationError("Uploaded file is empty.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ValidationError("File too large (max 10 MB).")

    dest = _knowledge_dir() / safe_name
    dest.write_bytes(raw)

    result = ingest_document(str(dest))
    if result.get("status") != "success":
        raise ValidationError(result.get("message", "Ingestion failed."))

    retriever = get_retriever(force_reload=True)

    return {
        "ok": True,
        "filename": safe_name,
        "chunks_created": result.get("chunks_created", 0),
        "metadata": result.get("metadata", {}),
        "index_chunks": len(retriever.chunks),
        "message": "Document ingested and knowledge index refreshed.",
    }
