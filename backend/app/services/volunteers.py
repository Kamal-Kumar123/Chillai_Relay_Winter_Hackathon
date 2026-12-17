"""Volunteer service."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from app.core.errors import ValidationError
from app.core.logging import logger
from app.repositories import assignments as asgn_repo
from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import audit as audit_repo
from app.repositories import notifications as notif_repo
from app.repositories import users as users_repo


def _notify_coordinators(message: str, related_entity_id: str, notif_type: str = "delivery_status_changed") -> None:
    """Notify all coordinator users + seeded coord org inbox."""
    recipients: Set[str] = {"org-coord-1"}
    try:
        for c in users_repo.list_users_by_role("coordinator"):
            uid = c.get("user_id")
            if uid:
                recipients.add(uid)
            oid = c.get("organisation_id")
            if oid:
                recipients.add(oid)
    except Exception as e:
        logger.warning(f"Could not list coordinators for notify: {e}")
    for rid in recipients:
        notif_repo.create_notification({
            "recipient_id": rid,
            "type": notif_type,
            "message": message,
            "related_entity_id": related_entity_id,
        })


def list_open_assignments() -> List[Dict[str, Any]]:
    return asgn_repo.list_assignments(status="open")


def list_available_volunteers() -> List[Dict[str, Any]]:
    """Volunteers a coordinator can assign as drivers."""
    volunteers = users_repo.list_users_by_role("volunteer")
    return [
        {
            "user_id": v.get("user_id"),
            "display_name": v.get("display_name") or v.get("email") or v.get("user_id"),
            "email": v.get("email"),
        }
        for v in volunteers
        if v.get("user_id")
    ]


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


def assign_volunteer(
    assignment_id: str, volunteer_id: str, actor_id: str
) -> Dict[str, Any]:
    """Coordinator selects a driver/volunteer for an open assignment."""
    volunteer = users_repo.get_user(volunteer_id)
    if not volunteer:
        raise ValidationError("Volunteer not found. They must sign in once first.")
    if volunteer.get("role") != "volunteer":
        raise ValidationError("Selected user is not a volunteer.")

    result = asgn_repo.claim_assignment(assignment_id, volunteer_id)
    name = volunteer.get("display_name") or volunteer.get("email") or volunteer_id

    notif_repo.create_notification({
        "recipient_id": volunteer_id,
        "type": "assignment_assigned",
        "message": f"You were assigned delivery {assignment_id} by the coordinator.",
        "related_entity_id": assignment_id,
    })
    notif_repo.create_notification({
        "recipient_id": result["destination_organisation_id"],
        "type": "assignment_claimed",
        "message": f"Assignment {assignment_id} assigned to volunteer {name}.",
        "related_entity_id": assignment_id,
    })

    audit_repo.record_event(
        actor_id=actor_id,
        action="assignment_assigned",
        entity_type="assignment",
        entity_id=assignment_id,
        metadata={"volunteer_id": volunteer_id},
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

    dest = assignment.get("destination_organisation_id")
    if dest:
        notif_repo.create_notification({
            "recipient_id": dest,
            "type": "assignment_delivered",
            "message": (
                f"Assignment {assignment_id} delivered to your location. "
                "Please Confirm Receipt to update delivered counts."
            ),
            "related_entity_id": assignment_id,
        })

    audit_repo.record_event(
        actor_id=volunteer_id,
        action="assignment_delivered",
        entity_type="assignment",
        entity_id=assignment_id,
    )

    return result


def confirm_receipt(
    assignment_id: str,
    actor_id: str,
    *,
    role: str = "ngo",
    organisation_id: str = "",
) -> Dict[str, Any]:
    assignment = asgn_repo.get_assignment(assignment_id)
    if assignment.get("status") != "delivered":
        raise ValidationError("Can only confirm receipt for delivered assignments.")

    if role == "ngo":
        dest = assignment.get("destination_organisation_id")
        if organisation_id and dest and organisation_id != dest:
            raise ValidationError("Only the destination NGO can confirm receipt for this assignment.")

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

    # Notify volunteer + coordinators that receipt landed
    vol_id = assignment.get("volunteer_id")
    if vol_id:
        notif_repo.create_notification({
            "recipient_id": vol_id,
            "type": "receipt_confirmed",
            "message": f"NGO confirmed receipt for assignment {assignment_id}. Delivery complete.",
            "related_entity_id": assignment_id,
        })
    _notify_coordinators(
        f"Receipt confirmed for {assignment_id}. Delivered counts updated.",
        assignment_id,
        "receipt_confirmed",
    )

    audit_repo.record_event(
        actor_id=actor_id,
        action="receipt_confirmed",
        entity_type="assignment",
        entity_id=assignment_id,
    )

    return result


def cancel_assignment(
    assignment_id: str,
    actor_id: str,
    *,
    role: str = "coordinator",
) -> Dict[str, Any]:
    assignment = asgn_repo.get_assignment(assignment_id)
    if assignment["status"] not in ("open", "claimed"):
        raise ValidationError("Can only cancel open or claimed assignments.")

    if role == "volunteer":
        if assignment["status"] != "claimed" or assignment.get("volunteer_id") != actor_id:
            raise ValidationError("Volunteers can only cancel their own claimed assignments.")
    elif role != "coordinator":
        raise ValidationError("Only the assigned volunteer or a coordinator can cancel.")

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

    dest = assignment.get("destination_organisation_id")
    if dest:
        notif_repo.create_notification({
            "recipient_id": dest,
            "type": "assignment_cancelled",
            "message": f"Assignment {assignment_id} was cancelled. Inventory released.",
            "related_entity_id": assignment_id,
        })
    if role == "volunteer":
        _notify_coordinators(
            f"Volunteer cancelled assignment {assignment_id}. Inventory released.",
            assignment_id,
            "assignment_cancelled",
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

    _notify_coordinators(
        f"Assignment {assignment_id} disrupted: {reason}. Inventory released for reallocation.",
        assignment_id,
        "delivery_status_changed",
    )
    dest = assignment.get("destination_organisation_id")
    if dest:
        notif_repo.create_notification({
            "recipient_id": dest,
            "type": "delivery_status_changed",
            "message": f"Assignment {assignment_id} disrupted: {reason}.",
            "related_entity_id": assignment_id,
        })

    # Open a replanning proposal so coordinator can cancel remaining work & reallocate
    try:
        from app.services import replanning as replan_service

        replan_service.create_disruption_proposal(assignment_id, reason)
    except Exception as e:
        logger.warning(f"Could not create disruption replanning proposal: {e}")

    audit_repo.record_event(
        actor_id=volunteer_id,
        action="assignment_disrupted",
        entity_type="assignment",
        entity_id=assignment_id,
        metadata={"reason": reason, "prior_status": prior_status, "inventory_released": True},
    )

    return result
