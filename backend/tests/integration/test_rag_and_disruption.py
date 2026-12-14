"""RAG corpus wiring + disruption inventory release."""
from __future__ import annotations

import pytest

from app.repositories import inventory as inv_repo
from app.repositories import assignments as asgn_repo
from app.services import volunteers as vol_service
from app.ai.tools import execute_tool
from app.rag.retriever import get_retriever
from app.rag.ingestion import ingest_directory
from pathlib import Path


@pytest.fixture(scope="module")
def knowledge_indexed():
    knowledge_dir = Path(__file__).resolve().parents[3] / "data" / "knowledge"
    assert knowledge_dir.exists(), "data/knowledge must exist with docs"
    results = ingest_directory(str(knowledge_dir))
    assert any(r.get("chunks_created", 0) > 0 for r in results)
    # Force reload retriever
    from app.rag import retriever as retriever_mod
    retriever_mod._retriever = None
    return results


@pytest.mark.asyncio
async def test_retrieve_relief_guidance_uses_rag(knowledge_indexed):
    result = await execute_tool(
        "retrieve_relief_guidance",
        query="Who should be prioritized during extreme cold?",
    )
    assert result["source"] == "rag_knowledge_base"
    assert result["chunks_searched"] > 0
    assert result["citations"]
    assert result["guidance"]


def test_rag_retriever_finds_kit_guidance(knowledge_indexed):
    retriever = get_retriever()
    hits = retriever.retrieve("winter kit blanket jacket socks", top_k=3)
    assert hits
    joined = " ".join(h["text"].lower() for h in hits)
    assert "kit" in joined or "blanket" in joined


def test_disruption_releases_reserved_inventory(unique_id):
    inv = inv_repo.create_inventory({
        "organisation_id": f"org-centre-d-{unique_id}",
        "category": "socks",
        "size": "one_size",
        "beneficiary_group": "any",
        "condition": "new",
        "total_accepted_quantity": 5,
    })
    # Manually reserve 2 units to simulate post-approve state
    inv_repo.update_inventory(
        inv["inventory_id"],
        {"available_quantity": 3, "reserved_quantity": 2},
        inv["version"],
    )
    asgn = asgn_repo.create_assignment({
        "plan_id": f"plan-d-{unique_id}",
        "request_id": f"req-d-{unique_id}",
        "source_organisation_id": f"org-centre-d-{unique_id}",
        "destination_organisation_id": f"org-ngo-d-{unique_id}",
        "items": [{"inventory_id": inv["inventory_id"], "category": "socks", "quantity": 2}],
    })
    claimed = asgn_repo.claim_assignment(asgn["assignment_id"], f"vol-{unique_id}")
    assert claimed["status"] == "claimed"

    result = vol_service.report_disruption(
        asgn["assignment_id"], f"vol-{unique_id}", "Road blocked by snowfall"
    )
    assert result["status"] == "disrupted"

    after = inv_repo.get_inventory(inv["inventory_id"])
    assert after["reserved_quantity"] == 0
    assert after["available_quantity"] == 5
