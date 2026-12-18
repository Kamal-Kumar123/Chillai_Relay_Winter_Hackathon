"""Document ingestion pipeline for RAG."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.logging import logger
from app.rag.chunking import chunk_text


def ingest_document(filepath: str) -> Dict[str, Any]:
    path = Path(filepath)
    if not path.exists():
        return {"status": "error", "message": f"File not found: {filepath}"}

    ext = path.suffix.lower()
    text = ""
    pages = []

    if ext == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                text += page_text + "\n"
                pages.append({"page": i + 1, "text": page_text})
        except ImportError:
            return {"status": "error", "message": "PyPDF not installed"}
        except Exception as e:
            return {"status": "error", "message": f"PDF read error: {e}"}
    elif ext == ".docx":
        try:
            from docx import Document

            doc = Document(str(path))
            text = "\n".join(p.text for p in doc.paragraphs if p.text)
            pages = [{"page": 1, "text": text}]
        except ImportError:
            return {"status": "error", "message": "python-docx not installed"}
        except Exception as e:
            return {"status": "error", "message": f"DOCX read error: {e}"}
    elif ext in (".txt", ".md"):
        text = path.read_text(encoding="utf-8", errors="replace")
        pages = [{"page": 1, "text": text}]
    else:
        return {"status": "error", "message": f"Unsupported format: {ext}"}

    all_chunks = []
    for page_info in pages:
        chunks = chunk_text(
            text=page_info["text"],
            source=path.name,
            page_number=page_info["page"],
        )
        all_chunks.extend(chunks)

    file_hash = hashlib.sha256(text.encode()).hexdigest()

    metadata = {
        "filename": path.name,
        "filepath": str(path),
        "file_hash": file_hash,
        "total_pages": len(pages),
        "total_chunks": len(all_chunks),
        "total_words": len(text.split()),
    }

    storage_path = Path(settings.LOCAL_STORAGE_PATH) / "rag_index"
    storage_path.mkdir(parents=True, exist_ok=True)

    chunks_file = storage_path / f"{path.stem}_chunks.json"
    with open(chunks_file, "w") as f:
        json.dump({"metadata": metadata, "chunks": all_chunks}, f, indent=2)

    logger.info(f"Ingested {path.name}: {len(all_chunks)} chunks")
    return {
        "status": "success",
        "metadata": metadata,
        "chunks_created": len(all_chunks),
    }


def ingest_directory(directory: str) -> List[Dict[str, Any]]:
    dir_path = Path(directory)
    if not dir_path.exists():
        return [{"status": "error", "message": f"Directory not found: {directory}"}]

    results = []
    for file in dir_path.iterdir():
        if file.suffix.lower() in (".pdf", ".txt", ".md", ".docx"):
            result = ingest_document(str(file))
            results.append(result)

    return results


def delete_document(filename: str) -> Dict[str, Any]:
    """Remove uploaded file + chunk index for a knowledge document."""
    safe = Path(filename).name
    knowledge_dir = Path(settings.LOCAL_STORAGE_PATH) / "knowledge"
    storage_path = Path(settings.LOCAL_STORAGE_PATH) / "rag_index"
    stem = Path(safe).stem

    removed = []
    file_path = knowledge_dir / safe
    if file_path.is_file():
        file_path.unlink()
        removed.append(str(file_path))

    chunks_file = storage_path / f"{stem}_chunks.json"
    if chunks_file.is_file():
        chunks_file.unlink()
        removed.append(str(chunks_file))

    if not removed:
        return {"status": "error", "message": f"Document not found: {safe}"}

    logger.info(f"Deleted knowledge document {safe}: {removed}")
    return {"status": "success", "filename": safe, "removed": removed}
