"""Knowledge chatbot: ingest/delete, refuse, memory store, extractive fallback."""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from app.core.config import settings
from app.rag import chat_store
from app.rag.chat import answer_from_context, extractive_answer, retrieve_for_question
from app.rag.ingestion import delete_document, ingest_document
from app.rag.retriever import get_retriever


@pytest.fixture
def rag_tmp(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "LOCAL_STORAGE_PATH", str(tmp_path))
    monkeypatch.setattr(settings, "KNOWLEDGE_EXTRACTIVE_FALLBACK", True)
    # Reset singleton retriever + chat db path
    import app.rag.retriever as retriever_mod

    retriever_mod._retriever = None
    (tmp_path / "knowledge").mkdir(parents=True, exist_ok=True)
    (tmp_path / "rag_index").mkdir(parents=True, exist_ok=True)
    return tmp_path


def test_ingest_replace_delete_refreshes_index(rag_tmp):
    doc = rag_tmp / "knowledge" / "winter_kit.txt"
    doc.write_text(
        "Winter kit includes blankets jackets and socks for cold weather relief.",
        encoding="utf-8",
    )
    r1 = ingest_document(str(doc))
    assert r1["status"] == "success"
    assert r1["chunks_created"] > 0

    get_retriever(force_reload=True)
    hits = get_retriever().retrieve("blankets jackets socks", top_k=3)
    assert hits

    # Replace same filename content
    doc.write_text(
        "Updated guidance: prioritize elderly for jacket distribution in Kashmir winters.",
        encoding="utf-8",
    )
    r2 = ingest_document(str(doc))
    assert r2["status"] == "success"
    get_retriever(force_reload=True)
    hits2 = get_retriever().retrieve("elderly jacket Kashmir", top_k=3)
    assert hits2
    joined = " ".join(h["text"].lower() for h in hits2)
    assert "elderly" in joined or "jacket" in joined

    deleted = delete_document("winter_kit.txt")
    assert deleted["status"] == "success"
    get_retriever(force_reload=True)
    assert get_retriever().chunks == []


@pytest.mark.asyncio
async def test_refuse_when_no_context(rag_tmp):
    get_retriever(force_reload=True)
    result = await answer_from_context("quantum entanglement protocols", [])
    assert result["mode"] == "refuse"
    assert "enough information" in result["answer"].lower()
    assert result["citations"] == []


@pytest.mark.asyncio
async def test_extractive_fallback_on_llm_failure(rag_tmp):
    doc = rag_tmp / "knowledge" / "shelter.txt"
    doc.write_text(
        "Minimum shelter space is 3.5 square metres per person in winter relief camps.",
        encoding="utf-8",
    )
    ingest_document(str(doc))
    get_retriever(force_reload=True)
    _, results, _ = await retrieve_for_question("shelter space per person", history=[])
    assert results

    with patch("app.rag.chat.get_knowledge_llm", side_effect=RuntimeError("Groq rate limit (429)")):
        out = await answer_from_context("shelter space per person", results)
    assert out["mode"] == "extractive"
    assert out["citations"]
    assert "3.5" in out["answer"] or "Source:" in out["answer"]


def test_chat_memory_persists_follow_up_turns(rag_tmp):
    chat_store.init_chat_db()
    session = chat_store.create_session("user-test", title="Test")
    chat_store.add_message(session["id"], "user", "What about blankets?")
    chat_store.add_message(
        session["id"],
        "assistant",
        "Blankets are part of the winter kit.",
        citations=[{"source": "kit.txt", "page": 1}],
        mode="extractive",
    )
    chat_store.add_message(session["id"], "user", "aur socks?")
    msgs = chat_store.list_messages(session["id"])
    assert len(msgs) == 3
    assert msgs[0]["role"] == "user"
    assert msgs[2]["content"] == "aur socks?"
    assert msgs[1]["citations"][0]["source"] == "kit.txt"

    listed = chat_store.list_sessions("user-test")
    assert any(s["id"] == session["id"] for s in listed)


@pytest.mark.asyncio
async def test_hindi_query_retrieves_english_doc(rag_tmp):
    doc = rag_tmp / "knowledge" / "blankets_hi.txt"
    doc.write_text(
        "Blankets jackets and thermal socks are required for winter kit distribution.",
        encoding="utf-8",
    )
    ingest_document(str(doc))
    get_retriever(force_reload=True)

    # Hinglish / Hindi-mixed query still contains English keywords BM25 can match
    with patch("app.rag.chat.rewrite_query", new=AsyncMock(return_value="blankets jackets winter kit")):
        search_q, results, citations = await retrieve_for_question(
            "blanket aur jacket kitne chahiye?",
            history=[],
        )
    assert search_q
    assert results
    assert citations
    joined = " ".join(h["text"].lower() for h in results)
    assert "blanket" in joined or "jacket" in joined


def test_extractive_answer_template():
    text = extractive_answer(
        "kits?",
        [{"source": "a.pdf", "page_number": 2, "text": "Kit has 2 blankets.", "relevance_score": 1.0}],
    )
    assert "Sources" in text
    assert "[Source: a.pdf, page 2]" in text
