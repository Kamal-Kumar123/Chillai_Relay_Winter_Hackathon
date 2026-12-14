"""Allocation validation."""
from __future__ import annotations

from typing import Any, Dict, List


def validate_allocation(
    allocations: List[Dict[str, Any]],
    inventory: List[Dict[str, Any]],
    requests: List[Dict[str, Any]],
) -> Dict[str, Any]:
    errors = []

    inv_map = {inv["inventory_id"]: inv for inv in inventory}
    req_map = {req["request_id"]: req for req in requests}

    inv_allocated = {}
    for alloc in allocations:
        inv_id = alloc["inventory_id"]
        qty = alloc["quantity"]

        if qty < 0:
            errors.append(f"Negative allocation: {inv_id} -> {qty}")
            continue

        if inv_id not in inv_map:
            errors.append(f"Unknown inventory: {inv_id}")
            continue

        inv_allocated[inv_id] = inv_allocated.get(inv_id, 0) + qty
        if inv_allocated[inv_id] > inv_map[inv_id].get("available_quantity", 0):
            errors.append(
                f"Over-allocation for {inv_id}: "
                f"allocated={inv_allocated[inv_id]}, "
                f"available={inv_map[inv_id].get('available_quantity', 0)}"
            )

    req_allocated: Dict[str, Dict[str, int]] = {}
    for alloc in allocations:
        req_id = alloc["request_id"]
        cat = alloc.get("category", "unknown")
        if req_id not in req_allocated:
            req_allocated[req_id] = {}
        req_allocated[req_id][cat] = req_allocated[req_id].get(cat, 0) + alloc["quantity"]

    for req_id, cats in req_allocated.items():
        if req_id not in req_map:
            errors.append(f"Unknown request: {req_id}")
            continue
        req = req_map[req_id]
        for item in req.get("requested_items", []):
            cat = item.get("category", "")
            allocated = cats.get(cat, 0)
            requested = item.get("quantity", 0)
            if allocated > requested:
                errors.append(
                    f"Over-fulfilment for {req_id}/{cat}: "
                    f"allocated={allocated}, requested={requested}"
                )

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "allocations_checked": len(allocations),
    }
