"""Replanning service for weather-aware dynamic replanning."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.errors import ValidationError
from app.core.logging import logger
from app.repositories import replanning as replan_repo
from app.repositories import assignments as asgn_repo
from app.repositories import weather as weather_repo
from app.repositories import audit as audit_repo
from app.repositories import notifications as notif_repo
from app.services import volunteers as vol_service


def generate_replanning_proposal(location_id: Optional[str] = None) -> Dict[str, Any]:
    snapshots = weather_repo.list_snapshots()
    if location_id:
        snapshots = [s for s in snapshots if s["location_id"] == location_id]

    high_risk_locations = []
    for snap in snapshots:
        risk = snap.get("risk_indicators", {})
        if isinstance(risk, dict) and risk.get("overall_risk") in ("high", "severe"):
            high_risk_locations.append(snap)

    if not high_risk_locations:
        return {"status": "no_action", "message": "No high-risk weather detected."}

    pending_assignments = asgn_repo.list_assignments(status="open")
    claimed_assignments = asgn_repo.list_assignments(status="claimed")
    affected = pending_assignments + claimed_assignments

    if not affected:
        return {"status": "no_action", "message": "No pending assignments to replan."}

    affected_plan_ids = list(set(a["plan_id"] for a in affected))
    affected_assignment_ids = [a["assignment_id"] for a in affected]

    proposal = replan_repo.create_proposal({
        "affected_plan_ids": affected_plan_ids,
        "affected_assignment_ids": affected_assignment_ids,
        "original_versions": {a["assignment_id"]: a["version"] for a in affected},
        "previous_plan": {"assignments": [{"id": a["assignment_id"], "status": a["status"]} for a in affected]},
        "proposed_plan": {
            "action": "delay_or_reassign",
            "reason": "Weather risk escalation",
            "affected_count": len(affected),
        },
        "weather_snapshot_id": high_risk_locations[0]["location_id"] if high_risk_locations else None,
        "reason": f"Severe weather detected at {len(high_risk_locations)} location(s). "
                  f"{len(affected)} assignments may be affected.",
    })

    notif_repo.create_notification({
        "recipient_id": "org-coord-1",
        "type": "weather_risk_detected",
        "message": f"Weather replanning proposal created: {proposal['proposal_id']}",
        "related_entity_id": proposal["proposal_id"],
    })

    return proposal


def get_proposal(proposal_id: str) -> Dict[str, Any]:
    return replan_repo.get_proposal(proposal_id)


def list_proposals() -> List[Dict[str, Any]]:
    return replan_repo.list_proposals()


def approve_proposal(proposal_id: str, actor_id: str) -> Dict[str, Any]:
    """Approve proposal: cancel affected open/claimed assignments AND release reserved stock."""
    proposal = replan_repo.get_proposal(proposal_id)
    if proposal.get("status") != "pending":
        raise ValidationError(f"Proposal status '{proposal.get('status')}' is not pending")

    cancelled: List[str] = []
    failed: List[Dict[str, str]] = []

    for asgn_id in proposal.get("affected_assignment_ids", []):
        try:
            assignment = asgn_repo.get_assignment(asgn_id)
            # Only open/claimed still hold reserved inventory — cancel_assignment releases it
            if assignment["status"] in ("open", "claimed"):
                vol_service.cancel_assignment(asgn_id, actor_id)
                cancelled.append(asgn_id)
            else:
                logger.info(
                    f"Skipping assignment {asgn_id} during replan "
                    f"(status={assignment['status']}, already past reservation)"
                )
        except Exception as e:
            logger.warning(f"Could not cancel assignment {asgn_id}: {e}")
            failed.append({"assignment_id": asgn_id, "error": str(e)})

    result = replan_repo.update_proposal_status(proposal_id, "approved", actor_id)
    result["cancelled_assignments"] = cancelled
    result["failed_cancellations"] = failed
    result["inventory_released"] = len(cancelled) > 0

    notif_repo.create_notification({
        "recipient_id": "org-coord-1",
        "type": "replanning_approved",
        "message": (
            f"Replanning proposal {proposal_id} approved. "
            f"Cancelled {len(cancelled)} assignment(s); reserved inventory released."
        ),
        "related_entity_id": proposal_id,
    })

    audit_repo.record_event(
        actor_id=actor_id,
        action="replanning_approved",
        entity_type="replanning_proposal",
        entity_id=proposal_id,
        metadata={
            "cancelled_count": len(cancelled),
            "failed_count": len(failed),
            "inventory_released": len(cancelled) > 0,
        },
    )

    return result


def reject_proposal(proposal_id: str, actor_id: str) -> Dict[str, Any]:
    proposal = replan_repo.get_proposal(proposal_id)
    if proposal.get("status") != "pending":
        raise ValidationError(f"Proposal status '{proposal.get('status')}' is not pending")

    result = replan_repo.update_proposal_status(proposal_id, "rejected", actor_id)

    audit_repo.record_event(
        actor_id=actor_id,
        action="replanning_rejected",
        entity_type="replanning_proposal",
        entity_id=proposal_id,
    )

    return result
