"""Citation generation for RAG responses (non-session search helper)."""
from __future__ import annotations

from typing import Any, Dict

from app.rag.chat import answer_from_context, retrieve_for_question


async def search_knowledge(query: str, top_k: int = 5) -> Dict[str, Any]:
    _, results, _ = await retrieve_for_question(query, history=[], top_k=top_k)
    return await answer_from_context(query, results)