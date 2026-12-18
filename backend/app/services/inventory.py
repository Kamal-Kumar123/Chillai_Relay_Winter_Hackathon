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
    qty = int(data.get("total_accepted_quantity", 0) or 0)
    if qty < 1:
        raise ValidationError("Quantity must be at least 1.")
    if qty > 100_000:
        raise ValidationError("Quantity cannot exceed 100,000 per donation entry.")
    if not (data.get("organisation_id") or "").strip():
        raise ValidationError("Collection centre is required.")

    # Fill centre/location from organisation registry when omitted
    if not data.get("centre_name") or not data.get("location_name"):
        try:
            from app.repositories import organisations as org_repo
            org = org_repo.get_organisation(data["organisation_id"])
            data.setdefault("centre_name", org.get("name", ""))
            data["centre_name"] = data.get("centre_name") or org.get("name", "")
            data["location_name"] = data.get("location_name") or org.get("location_name", "")
        except Exception:
            pass

    if not (data.get("location_name") or "").strip():
        # Personal Google-signup centres may not have set a location yet
        data["location_name"] = (data.get("centre_name") or data.get("organisation_id") or "Unknown").strip()

    item = inventory_repo.create_inventory(data)

    audit_repo.record_event(
        actor_id=actor_id,
        action="inventory_created",
        entity_type="inventory",
        entity_id=item["inventory_id"],
        metadata={
            "category": data["category"],
            "quantity": data["total_accepted_quantity"],
            "centre_name": item.get("centre_name"),
            "location_name": item.get("location_name"),
            "donor_name": item.get("donor_name"),
        },
    )

    logger.info(f"Inventory created: {item['inventory_id']}")
    return item


def get_inventory_item(inventory_id: str) -> Dict[str, Any]:
    return inventory_repo.get_inventory(inventory_id)


def list_inventory_items(
    organisation_id: Optional[str] = None,
    category: Optional[str] = None,
    location_name: Optional[str] = None,
) -> List[Dict[str, Any]]:
    return inventory_repo.list_inventory(
        organisation_id=organisation_id,
        category=category,
        location_name=location_name,
    )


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


def get_inventory_summary(organisation_id: Optional[str] = None) -> Dict[str, Any]:
    items = inventory_repo.list_inventory(organisation_id=organisation_id)
    unique_keys = {
        (
            item.get("organisation_id"),
            item.get("location_name"),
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
        "by_location": {},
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

        loc = item.get("location_name") or item.get("centre_name") or item.get("organisation_id") or "unknown"
        summary["by_location"][loc] = summary["by_location"].get(loc, 0) + item.get("available_quantity", 0)

    return summary


def get_available_inventory() -> List[Dict[str, Any]]:
    return inventory_repo.get_available_inventory()
