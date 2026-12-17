"""Relief requests service."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.errors import ValidationError
from app.core.logging import logger
from app.repositories import requests as req_repo
from app.repositories import audit as audit_repo
from app.repositories import notifications as notif_repo


def create_relief_request(data: Dict[str, Any], actor_id: str) -> Dict[str, Any]:
    if not data.get("requested_items") and not data.get("requested_kits"):
        raise ValidationError("At least one item or kit must be requested.")

    request = req_repo.create_request(data)

    audit_repo.record_event(
        actor_id=actor_id,
        action="request_created",
        entity_type="relief_request",
        entity_id=request["request_id"],
    )

    return request


def get_relief_request(request_id: str) -> Dict[str, Any]:
    return req_repo.get_request(request_id)


def list_relief_requests(
    organisation_id: Optional[str] = None,
    status: Optional[str] = None,
) -> List[Dict[str, Any]]:
    return req_repo.list_requests(organisation_id=organisation_id, status=status)


def update_relief_request(
    request_id: str, updates: Dict[str, Any], actor_id: str
) -> Dict[str, Any]:
    current = req_repo.get_request(request_id)
    if current["status"] in ("fulfilled", "cancelled"):
        raise ValidationError(f"Cannot update request in status '{current['status']}'")

    result = req_repo.update_request(request_id, updates, current["version"])

    audit_repo.record_event(
        actor_id=actor_id,
        action="request_updated",
        entity_type="relief_request",
        entity_id=request_id,
    )

    return result


def confirm_request(request_id: str, actor_id: str) -> Dict[str, Any]:
    current = req_repo.get_request(request_id)
    if current["status"] not in ("draft", "pending_confirmation"):
        raise ValidationError(f"Cannot confirm request in status '{current['status']}'")

    result = req_repo.update_request_status(request_id, "confirmed", current["version"])

    dest = current.get("destination") or "unspecified destination"
    items = current.get("requested_items") or []
    item_summary = ", ".join(
        f"{i.get('quantity')}× {i.get('category')}" for i in items[:4]
    ) or "items"
    notif_repo.create_notification({
        "recipient_id": "org-coord-1",
        "type": "request_confirmed",
        "message": (
            f"NGO confirmed request {request_id} for {dest} "
            f"({item_summary}). Ready for planner."
        ),
        "related_entity_id": request_id,
    })

    audit_repo.record_event(
        actor_id=actor_id,
        action="request_confirmed",
        entity_type="relief_request",
        entity_id=request_id,
    )

    return result


def cancel_request(request_id: str, actor_id: str) -> Dict[str, Any]:
    current = req_repo.get_request(request_id)
    if current["status"] in ("fulfilled", "cancelled"):
        raise ValidationError(f"Cannot cancel request in status '{current['status']}'")

    result = req_repo.update_request_status(request_id, "cancelled", current["version"])

    audit_repo.record_event(
        actor_id=actor_id,
        action="request_cancelled",
        entity_type="relief_request",
        entity_id=request_id,
    )

    return result
