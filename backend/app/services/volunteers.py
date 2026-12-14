"""Volunteer service."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.errors import ValidationError
from app.core.logging import logger
from app.repositories import assignments as asgn_repo
from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import audit as audit_repo
from app.repositories import notifications as notif_repo


def list_open_assignments() -> List[Dict[str, Any]]:
    return asgn_repo.list_assignments(status="open")


def claim_assignment(assignment_id: str, volunteer_id: str) -> Dict[str, Any]:
    result = asgn_repo.claim_assignment(assignment_id, volunteer_id)

    notif_repo.create_notification({
        "recipient_id": result["destination_organisation_id"],
        "type": "assignment_claimed",
        "message": f"Assignment {assignment_id} has been claimed by a volunteer.",
        "related_entity_id": assignment_id,
    })

    audit_repo.record_event(
        actor_id=volunteer_id,
        action="assignment_claimed",
        entity_type="assignment",
        entity_id=assignment_id,
    )

    return result


def pickup_assignment(assignment_id: str, volunteer_id: str) -> Dict[str, Any]:
    assignment = asgn_repo.get_assignment(assignment_id)
    if assignment.get("volunteer_id") != volunteer_id:
        raise ValidationError("Only the assigned volunteer can pickup.")

    result = asgn_repo.transition_assignment(assignment_id, "picked_up", assignment["version"])

    for item in assignment.get("items", []):
        inv = inv_repo.get_inventory(item["inventory_id"])
        inv_repo.update_inventory(
            item["inventory_id"],
            {
                "reserved_quantity": inv["reserved_quantity"] - item["quantity"],
                "dispatched_quantity": inv["dispatched_quantity"] + item["quantity"],
            },
            inv["version"],
        )

    audit_repo.record_event(
        actor_id=volunteer_id,
        action="assignment_picked_up",
        entity_type="assignment",
        entity_id=assignment_id,
    )

    return result


def deliver_assignment(assignment_id: str, volunteer_id: str) -> Dict[str, Any]:
    assignment = asgn_repo.get_assignment(assignment_id)
    if assignment.get("volunteer_id") != volunteer_id:
        raise ValidationError("Only the assigned volunteer can deliver.")

    result = asgn_repo.transition_assignment(assignment_id, "delivered", assignment["version"])

    audit_repo.record_event(
        actor_id=volunteer_id,
        action="assignment_delivered",
        entity_type="assignment",
        entity_id=assignment_id,
    )

    return result


def confirm_receipt(assignment_id: str, actor_id: str) -> Dict[str, Any]:
    assignment = asgn_repo.get_assignment(assignment_id)
    result = asgn_repo.transition_assignment(assignment_id, "receipt_confirmed", assignment["version"])

    for item in assignment.get("items", []):
        inv = inv_repo.get_inventory(item["inventory_id"])
        inv_repo.update_inventory(
            item["inventory_id"],
            {
                "dispatched_quantity": inv["dispatched_quantity"] - item["quantity"],
                "delivered_quantity": inv["delivered_quantity"] + item["quantity"],
            },
            inv["version"],
        )

    req = req_repo.get_request(assignment["request_id"])
    new_fulfilled = {**req.get("fulfilled_quantities", {})}
    for item in assignment.get("items", []):
        cat = item.get("category", "unknown")
        new_fulfilled[cat] = new_fulfilled.get(cat, 0) + item["quantity"]
    req_repo.update_request(assignment["request_id"], {"fulfilled_quantities": new_fulfilled}, req["version"])

    audit_repo.record_event(
        actor_id=actor_id,
        action="receipt_confirmed",
        entity_type="assignment",
        entity_id=assignment_id,
    )

    return result


def cancel_assignment(assignment_id: str, actor_id: str) -> Dict[str, Any]:
    assignment = asgn_repo.get_assignment(assignment_id)
    if assignment["status"] not in ("open", "claimed"):
        raise ValidationError("Can only cancel open or claimed assignments.")

    result = asgn_repo.transition_assignment(assignment_id, "cancelled", assignment["version"])

    for item in assignment.get("items", []):
        inv = inv_repo.get_inventory(item["inventory_id"])
        inv_repo.update_inventory(
            item["inventory_id"],
            {
                "reserved_quantity": inv["reserved_quantity"] - item["quantity"],
                "available_quantity": inv["available_quantity"] + item["quantity"],
            },
            inv["version"],
        )

    audit_repo.record_event(
        actor_id=actor_id,
        action="assignment_cancelled",
        entity_type="assignment",
        entity_id=assignment_id,
    )

    return result


def report_disruption(assignment_id: str, volunteer_id: str, reason: str) -> Dict[str, Any]:
    assignment = asgn_repo.get_assignment(assignment_id)
    if assignment.get("volunteer_id") != volunteer_id:
        raise ValidationError("Only the assigned volunteer can report disruption.")

    prior_status = assignment["status"]
    result = asgn_repo.transition_assignment(
        assignment_id, "disrupted", assignment["version"],
        extra_updates={"disruption_reason": reason},
    )

    # Release stock held by this assignment so it can be reallocated
    for item in assignment.get("items", []):
        inv = inv_repo.get_inventory(item["inventory_id"])
        qty = item["quantity"]
        updates: Dict[str, Any] = {"available_quantity": inv["available_quantity"] + qty}
        if prior_status == "claimed":
            updates["reserved_quantity"] = inv["reserved_quantity"] - qty
        elif prior_status == "picked_up":
            updates["dispatched_quantity"] = inv["dispatched_quantity"] - qty
        inv_repo.update_inventory(item["inventory_id"], updates, inv["version"])

    notif_repo.create_notification({
        "recipient_id": "org-coord-1",
        "type": "delivery_status_changed",
        "message": f"Assignment {assignment_id} disrupted: {reason}. Inventory released for reallocation.",
        "related_entity_id": assignment_id,
    })

    audit_repo.record_event(
        actor_id=volunteer_id,
        action="assignment_disrupted",
        entity_type="assignment",
        entity_id=assignment_id,
        metadata={"reason": reason, "prior_status": prior_status, "inventory_released": True},
    )

    return result
