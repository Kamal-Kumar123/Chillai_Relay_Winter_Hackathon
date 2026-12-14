"""Agent tools - read-only or proposal-generating operations."""
from __future__ import annotations

from typing import Any, Dict, List

from app.core.logging import logger


AVAILABLE_TOOLS = [
    "get_available_inventory",
    "get_confirmed_requests",
    "get_shelter_requirements",
    "get_weather_snapshot",
    "calculate_request_priority",
    "generate_allocation_proposal",
    "retrieve_relief_guidance",
    "compare_allocation_plans",
    "identify_at_risk_assignments",
]


async def execute_tool(tool_name: str, **kwargs) -> Any:
    tool_map = {
        "get_available_inventory": _get_available_inventory,
        "get_confirmed_requests": _get_confirmed_requests,
        "get_shelter_requirements": _get_shelter_requirements,
        "get_weather_snapshot": _get_weather_snapshot,
        "calculate_request_priority": _calculate_request_priority,
        "generate_allocation_proposal": _generate_allocation_proposal,
        "retrieve_relief_guidance": _retrieve_relief_guidance,
        "compare_allocation_plans": _compare_allocation_plans,
        "identify_at_risk_assignments": _identify_at_risk_assignments,
    }

    if tool_name not in tool_map:
        raise ValueError(f"Unknown tool: {tool_name}")

    return await tool_map[tool_name](**kwargs)


async def _get_available_inventory(**kwargs) -> Dict[str, Any]:
    from app.services.inventory import get_available_inventory, get_inventory_summary
    items = get_available_inventory()
    summary = get_inventory_summary()
    return {
        "total_items": len(items),
        "summary": summary,
        "top_categories": summary.get("by_category", {}),
    }


async def _get_confirmed_requests(**kwargs) -> Dict[str, Any]:
    from app.services.requests import list_relief_requests
    requests = list_relief_requests(status="confirmed")
    return {
        "total_requests": len(requests),
        "requests": [
            {
                "id": r["request_id"],
                "org": r["organisation_id"],
                "items": len(r.get("requested_items", [])),
                "status": r["status"],
                "deadline": r.get("deadline"),
            }
            for r in requests
        ],
    }


async def _get_shelter_requirements(**kwargs) -> Dict[str, Any]:
    from app.services.requests import list_relief_requests
    requests = list_relief_requests()
    shelters = {}
    for req in requests:
        org = req["organisation_id"]
        if org not in shelters:
            shelters[org] = {"total_items": 0, "requests": 0}
        shelters[org]["requests"] += 1
        shelters[org]["total_items"] += sum(
            i.get("quantity", 0) for i in req.get("requested_items", [])
        )
    return {"shelters": shelters}


async def _get_weather_snapshot(**kwargs) -> Dict[str, Any]:
    from app.repositories import weather as weather_repo
    snapshots = weather_repo.list_snapshots()
    return {
        "locations": len(snapshots),
        "snapshots": [
            {
                "location": s["location_id"],
                "risk": s.get("risk_indicators", {}).get("overall_risk", "unknown"),
                "source": s.get("source", "unknown"),
            }
            for s in snapshots
        ],
    }


async def _calculate_request_priority(**kwargs) -> Dict[str, Any]:
    from app.services.risk import calculate_priority_score
    return calculate_priority_score(
        weather_severity=kwargs.get("weather_severity", 50),
        vulnerability=kwargs.get("vulnerability", 50),
        deadline_urgency=kwargs.get("deadline_urgency", 50),
        shortage_severity=kwargs.get("shortage_severity", 50),
    )


async def _generate_allocation_proposal(**kwargs) -> Dict[str, Any]:
    """Draft a dry-run allocation proposal (does not persist / approve)."""
    from app.repositories import requests as req_repo
    from app.repositories import inventory as inv_repo
    from app.optimisation.greedy import greedy_allocate

    algorithm = kwargs.get("algorithm", "greedy")
    requests = req_repo.list_requests(status="confirmed")
    available = inv_repo.get_available_inventory()
    if not requests:
        return {"status": "no_confirmed_requests", "allocations": [], "shortages": []}
    if not available:
        return {"status": "no_available_inventory", "allocations": [], "shortages": []}

    if algorithm == "cp_sat":
        from app.optimisation.cp_sat import cpsat_allocate
        result = cpsat_allocate(requests, available)
    else:
        result = greedy_allocate(requests, available)

    return {
        "status": "draft_proposal",
        "requires_coordinator_approval": True,
        "algorithm": algorithm,
        "allocations_count": len(result.get("allocations", [])),
        "shortages_count": len(result.get("shortages", [])),
        "metrics": result.get("metrics", {}),
        "note": "This is a read-only draft. Use POST /allocations/generate then approve to apply.",
    }


async def _retrieve_relief_guidance(**kwargs) -> Dict[str, Any]:
    """Wire agent guidance tool to BM25 RAG knowledge base."""
    from app.rag.citations import search_knowledge

    query = (
        kwargs.get("query")
        or kwargs.get("question")
        or "winter relief guidelines priority populations kits weather response"
    )
    top_k = int(kwargs.get("top_k", 5))
    result = await search_knowledge(query, top_k=top_k)
    return {
        "guidance": result.get("answer", ""),
        "citations": result.get("citations", []),
        "chunks_searched": result.get("chunks_searched", 0),
        "source": "rag_knowledge_base",
    }


async def _compare_allocation_plans(**kwargs) -> Dict[str, Any]:
    from app.services.analytics import run_benchmark
    return run_benchmark()


async def _identify_at_risk_assignments(**kwargs) -> Dict[str, Any]:
    from app.repositories import assignments as asgn_repo
    pending = asgn_repo.list_assignments(status="open")
    claimed = asgn_repo.list_assignments(status="claimed")
    return {
        "at_risk": {
            "open_assignments": len(pending),
            "claimed_assignments": len(claimed),
            "total_at_risk": len(pending) + len(claimed),
        }
    }
