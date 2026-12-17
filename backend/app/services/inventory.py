"""Inventory service."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.errors import ValidationError
from app.core.logging import logger
from app.repositories import inventory as inventory_repo
from app.repositories import audit as audit_repo


def create_inventory_item(data: Dict[str, Any], actor_id: str) -> Dict[str, Any]:
    if data.get("condition") == "damaged":
        raise ValidationError("Damaged items cannot be accepted for allocation.")
    if data.get("total_accepted_quantity", 0) < 1:
        raise ValidationError("Quantity must be at least 1.")

    item = inventory_repo.create_inventory(data)

    audit_repo.record_event(
        actor_id=actor_id,
        action="inventory_created",
        entity_type="inventory",
        entity_id=item["inventory_id"],
        metadata={"category": data["category"], "quantity": data["total_accepted_quantity"]},
    )

    logger.info(f"Inventory created: {item['inventory_id']}")
    return item


def get_inventory_item(inventory_id: str) -> Dict[str, Any]:
    return inventory_repo.get_inventory(inventory_id)


def list_inventory_items(
    organisation_id: Optional[str] = None,
    category: Optional[str] = None,
) -> List[Dict[str, Any]]:
    return inventory_repo.list_inventory(organisation_id=organisation_id, category=category)


def update_inventory_item(
    inventory_id: str, updates: Dict[str, Any], actor_id: str
) -> Dict[str, Any]:
    current = inventory_repo.get_inventory(inventory_id)
    result = inventory_repo.update_inventory(inventory_id, updates, current["version"])

    audit_repo.record_event(
        actor_id=actor_id,
        action="inventory_updated",
        entity_type="inventory",
        entity_id=inventory_id,
        metadata={"updates": updates},
    )

    return result


def withdraw_inventory_item(
    inventory_id: str, quantity: int, reason: str, actor_id: str
) -> Dict[str, Any]:
    current = inventory_repo.get_inventory(inventory_id)
    result = inventory_repo.withdraw_inventory(inventory_id, quantity, current["version"])

    audit_repo.record_event(
        actor_id=actor_id,
        action="inventory_withdrawn",
        entity_type="inventory",
        entity_id=inventory_id,
        metadata={"quantity": quantity, "reason": reason},
    )

    return result


def get_inventory_summary() -> Dict[str, Any]:
    items = inventory_repo.list_inventory()
    unique_keys = {
        (
            item.get("organisation_id"),
            item.get("category"),
            item.get("size"),
            item.get("beneficiary_group"),
            item.get("condition"),
        )
        for item in items
    }
    summary = {
        "total_items": len(unique_keys),
        "total_available": 0,
        "total_reserved": 0,
        "total_dispatched": 0,
        "total_delivered": 0,
        "by_category": {},
        "by_beneficiary_group": {},
    }
    for item in items:
        summary["total_available"] += item.get("available_quantity", 0)
        summary["total_reserved"] += item.get("reserved_quantity", 0)
        summary["total_dispatched"] += item.get("dispatched_quantity", 0)
        summary["total_delivered"] += item.get("delivered_quantity", 0)

        cat = item.get("category", "unknown")
        summary["by_category"][cat] = summary["by_category"].get(cat, 0) + item.get("available_quantity", 0)

        bg = item.get("beneficiary_group", "any")
        summary["by_beneficiary_group"][bg] = summary["by_beneficiary_group"].get(bg, 0) + item.get("available_quantity", 0)

    return summary


def get_available_inventory() -> List[Dict[str, Any]]:
    return inventory_repo.get_available_inventory()
