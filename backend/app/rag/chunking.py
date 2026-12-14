"""Document chunking for RAG."""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List


def chunk_text(
    text: str,
    source: str,
    chunk_size: int = 400,
    overlap: int = 50,
    page_number: int = 1,
) -> List[Dict[str, Any]]:
    words = text.split()
    chunks = []
    idx = 0

    while idx < len(words):
        end = min(idx + chunk_size, len(words))
        chunk_words = words[idx:end]
        chunk_text = " ".join(chunk_words)

        chunk_id = hashlib.sha256(f"{source}:{idx}:{chunk_text[:100]}".encode()).hexdigest()[:16]

        chunks.append({
            "chunk_id": chunk_id,
            "text": chunk_text,
            "source": source,
            "page_number": page_number,
            "word_count": len(chunk_words),
            "start_word": idx,
            "end_word": end,
        })

        idx += chunk_size - overlap
        if idx >= len(words):
            break

    return chunks
