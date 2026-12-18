"""BM25-based document retriever for RAG."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.logging import logger


class BM25Retriever:
    def __init__(self):
        self.chunks: List[Dict[str, Any]] = []
        self.bm25 = None
        self._loaded = False

    def load_index(self):
        storage_path = Path(settings.LOCAL_STORAGE_PATH) / "rag_index"
        if not storage_path.exists():
            logger.warning("RAG index directory not found")
            return

        self.chunks = []
        for chunk_file in storage_path.glob("*_chunks.json"):
            try:
                with open(chunk_file) as f:
                    data = json.load(f)
                    self.chunks.extend(data.get("chunks", []))
            except Exception as e:
                logger.error(f"Error loading {chunk_file}: {e}")

        if not self.chunks:
            logger.warning("No RAG chunks loaded")
            return

        try:
            from rank_bm25 import BM25Okapi
            tokenized = [chunk["text"].lower().split() for chunk in self.chunks]
            self.bm25 = BM25Okapi(tokenized)
            self._loaded = True
            logger.info(f"BM25 index loaded with {len(self.chunks)} chunks")
        except ImportError:
            logger.warning("rank-bm25 not installed, RAG retrieval unavailable")
        except Exception as e:
            logger.error(f"BM25 index error: {e}")

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if not self._loaded or not self.bm25:
            self.load_index()

        if not self._loaded or not self.bm25:
            return []

        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)

        scored_chunks = list(zip(scores, self.chunks))
        scored_chunks.sort(key=lambda x: x[0], reverse=True)

        # Drop near-zero / negative hits so greetings & off-topic queries
        # do not feed unrelated passages into the LLM.
        min_score = 0.15
        results = []
        for score, chunk in scored_chunks[:top_k]:
            if float(score) < min_score:
                continue
            results.append({
                **chunk,
                "relevance_score": float(score),
            })

        return results

    def reload_index(self) -> None:
        """Force rebuild BM25 from current rag_index files."""
        self._loaded = False
        self.bm25 = None
        self.chunks = []
        self.load_index()

    @property
    def is_loaded(self) -> bool:
        return self._loaded


_retriever: Optional[BM25Retriever] = None


def get_retriever(force_reload: bool = False) -> BM25Retriever:
    global _retriever
    if _retriever is None:
        _retriever = BM25Retriever()
    if force_reload:
        _retriever.reload_index()
    return _retriever
