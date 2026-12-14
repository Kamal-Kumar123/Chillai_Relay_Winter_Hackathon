"""Greedy allocation algorithm."""
from __future__ import annotations

from typing import Any, Dict, List

from app.optimisation.compatibility import check_compatibility
from app.services.risk import (
    assess_vulnerability,
    assess_deadline_urgency,
    assess_shortage_severity,
    calculate_priority_score,
)


def greedy_allocate(
    requests: List[Dict[str, Any]],
    inventory: List[Dict[str, Any]],
    weather_severity: float = 0.0,
) -> Dict[str, Any]:
    scored_requests = []
    for req in requests:
        total_requested = sum(item.get("quantity", 0) for item in req.get("requested_items", []))
        total_available = 0
        for inv in inventory:
            for item in req.get("requested_items", []):
                if check_compatibility(inv, item):
                    total_available += inv.get("available_quantity", 0)

        priority = calculate_priority_score(
            weather_severity=weather_severity,
            vulnerability=assess_vulnerability(req.get("beneficiary_group", "any")),
            deadline_urgency=assess_deadline_urgency(req.get("deadline")),
            shortage_severity=assess_shortage_severity(total_requested, total_available),
        )
        scored_requests.append({
            "request": req,
            "priority_score": priority["priority_score"],
            "factors": priority["factors"],
        })

    scored_requests.sort(key=lambda x: (-x["priority_score"], x["request"].get("created_at", "")))

    remaining_inv = {}
    for inv in inventory:
        remaining_inv[inv["inventory_id"]] = inv.get("available_quantity", 0)

    allocations = []
    shortages = []
    total_allocated = 0

    for scored_req in scored_requests:
        req = scored_req["request"]
        for item in req.get("requested_items", []):
            needed = item.get("quantity", 0)
            allocated_for_item = 0

            for inv in inventory:
                if needed <= 0:
                    break
                remaining = remaining_inv.get(inv["inventory_id"], 0)
                if remaining <= 0:
                    continue
                if not check_compatibility(inv, item):
                    continue

                alloc_qty = min(needed, remaining)
                allocations.append({
                    "inventory_id": inv["inventory_id"],
                    "request_id": req["request_id"],
                    "category": item.get("category", ""),
                    "quantity": alloc_qty,
                    "size": inv.get("size"),
                    "beneficiary_group": inv.get("beneficiary_group"),
                })
                remaining_inv[inv["inventory_id"]] -= alloc_qty
                needed -= alloc_qty
                allocated_for_item += alloc_qty
                total_allocated += alloc_qty

            if needed > 0:
                shortages.append({
                    "request_id": req["request_id"],
                    "category": item.get("category", ""),
                    "needed": item.get("quantity", 0),
                    "allocated": allocated_for_item,
                    "deficit": needed,
                })

    return {
        "allocations": allocations,
        "shortages": shortages,
        "solver_status": "complete",
        "metrics": {
            "total_allocated": total_allocated,
            "total_shortages": len(shortages),
            "requests_processed": len(requests),
            "algorithm": "greedy",
        },
    }
