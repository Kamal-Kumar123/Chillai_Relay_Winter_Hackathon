"""Winter kit service."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.logging import logger
from app.repositories import inventory as inventory_repo

KIT_TEMPLATES = {
    "adult_standard": {
        "template_id": "adult_standard",
        "name": "Adult Winter Kit",
        "items": [
            {"category": "blanket", "quantity": 1},
            {"category": "jacket", "quantity": 1},
            {"category": "socks", "quantity": 1},
        ],
        "beneficiary_group": "adult",
    },
    "child_standard": {
        "template_id": "child_standard",
        "name": "Child Winter Kit",
        "items": [
            {"category": "blanket", "quantity": 1},
            {"category": "jacket", "quantity": 1},
            {"category": "socks", "quantity": 1},
        ],
        "beneficiary_group": "child",
    },
    "elderly_standard": {
        "template_id": "elderly_standard",
        "name": "Elderly Winter Kit",
        "items": [
            {"category": "blanket", "quantity": 1},
            {"category": "sweater", "quantity": 1},
            {"category": "socks", "quantity": 1},
        ],
        "beneficiary_group": "elderly",
    },
    "full_adult": {
        "template_id": "full_adult",
        "name": "Full Adult Winter Kit",
        "items": [
            {"category": "blanket", "quantity": 1},
            {"category": "jacket", "quantity": 1},
            {"category": "socks", "quantity": 1},
            {"category": "gloves", "quantity": 1},
            {"category": "winter_cap", "quantity": 1},
        ],
        "beneficiary_group": "adult",
    },
}


def get_templates() -> List[Dict[str, Any]]:
    return list(KIT_TEMPLATES.values())


def calculate_feasibility(
    template_id: Optional[str] = None,
    beneficiary_group: Optional[str] = None,
    size: Optional[str] = None,
) -> Dict[str, Any]:
    available = inventory_repo.get_available_inventory()

    available_by_cat: Dict[str, int] = {}
    for inv in available:
        cat = inv["category"]
        bg = inv.get("beneficiary_group", "any")
        s = inv.get("size", "one_size")

        if beneficiary_group and bg not in (beneficiary_group, "any"):
            continue
        if size and s not in (size, "one_size"):
            continue

        available_by_cat[cat] = available_by_cat.get(cat, 0) + inv["available_quantity"]

    templates = KIT_TEMPLATES
    if template_id:
        if template_id not in templates:
            return {"feasibility": [], "total_kits_possible": 0}
        templates = {template_id: templates[template_id]}

    results = []
    total = 0
    for tid, tmpl in templates.items():
        tmpl_bg = tmpl.get("beneficiary_group")
        if beneficiary_group and tmpl_bg and tmpl_bg != beneficiary_group:
            continue

        min_kits = float("inf")
        limiting = None
        items_avail = {}
        for kit_item in tmpl["items"]:
            cat = kit_item["category"]
            needed_per_kit = kit_item["quantity"]
            avail = available_by_cat.get(cat, 0)
            items_avail[cat] = avail
            possible = avail // needed_per_kit if needed_per_kit > 0 else 0
            if possible < min_kits:
                min_kits = possible
                limiting = cat

        max_kits = int(min_kits) if min_kits != float("inf") else 0
        results.append({
            "template_id": tid,
            "template_name": tmpl["name"],
            "max_complete_kits": max_kits,
            "limiting_item": limiting,
            "items_available": items_avail,
        })
        total += max_kits

    return {"feasibility": results, "total_kits_possible": total}
