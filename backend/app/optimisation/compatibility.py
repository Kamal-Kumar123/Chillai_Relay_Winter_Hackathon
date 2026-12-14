"""Inventory compatibility checking."""
from __future__ import annotations

from typing import Any, Dict


SIZE_COMPATIBILITY = {
    "child": {"child_s", "child_m", "child_l", "one_size"},
    "adult": {"xs", "s", "m", "l", "xl", "xxl", "one_size"},
    "elderly": {"s", "m", "l", "xl", "xxl", "one_size"},
    "any": {"xs", "s", "m", "l", "xl", "xxl", "child_s", "child_m", "child_l", "one_size"},
}

SIZE_FREE_CATEGORIES = {"blanket"}


def check_compatibility(inventory: Dict[str, Any], request_item: Dict[str, Any]) -> bool:
    if inventory.get("condition") == "damaged":
        return False

    if inventory.get("available_quantity", 0) <= 0:
        return False

    if inventory["category"] != request_item.get("category"):
        return False

    req_bg = request_item.get("beneficiary_group", "any")
    inv_bg = inventory.get("beneficiary_group", "any")

    if req_bg != "any" and inv_bg != "any" and req_bg != inv_bg:
        return False

    if inventory["category"] in SIZE_FREE_CATEGORIES:
        return True

    req_size = request_item.get("size")
    inv_size = inventory.get("size", "one_size")

    if not req_size or req_size == "one_size" or inv_size == "one_size":
        return True

    allowed_sizes = SIZE_COMPATIBILITY.get(req_bg, SIZE_COMPATIBILITY["any"])
    if inv_size not in allowed_sizes:
        return False

    if req_size and inv_size != req_size and inv_size != "one_size":
        return False

    return True
