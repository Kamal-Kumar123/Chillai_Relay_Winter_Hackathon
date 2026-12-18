"""Allocation service - orchestrates greedy and CP-SAT."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.errors import ValidationError
from app.core.logging import logger
from app.repositories import plans as plans_repo
from app.repositories import requests as req_repo
from app.repositories import inventory as inv_repo
from app.repositories import audit as audit_repo
from app.optimisation.greedy import greedy_allocate
from app.optimisation.cp_sat import cpsat_allocate
from app.optimisation.compatibility import check_compatibility


def _enrich_allocations(allocations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Attach centre / location from inventory batch so Planner UI can show pickup place."""
    enriched: List[Dict[str, Any]] = []
    for alloc in allocations or []:
        row = dict(alloc)
        inv_id = row.get("inventory_id")
        if inv_id and not (row.get("location_name") and row.get("centre_name")):
            try:
                inv = inv_repo.get_inventory(inv_id)
                row.setdefault("organisation_id", inv.get("organisation_id"))
                row.setdefault(
                    "centre_name",
                    inv.get("centre_name") or inv.get("organisation_id") or "",
                )
                row.setdefault("location_name", inv.get("location_name") or "")
            except Exception as e:
                logger.warning(f"Could not enrich allocation {inv_id}: {e}")
        enriched.append(row)
    return enriched


def generate_allocation(
    request_ids: Optional[List[str]] = None,
    algorithm: str = "cp_sat",
    actor_id: str = "system",
) -> Dict[str, Any]:
    if request_ids:
        requests = [req_repo.get_request(rid) for rid in request_ids]
    else:
        requests = req_repo.list_requests(status="confirmed")

    if not requests:
        raise ValidationError("No confirmed requests to allocate.")

    available = inv_repo.get_available_inventory()
    if not available:
        raise ValidationError("No available inventory for allocation.")

    # Reject any other pending plans so Reject → Generate stays clean
    for old in plans_repo.list_plans(status="pending_approval"):
        try:
            plans_repo.update_plan(old["plan_id"], {"status": "rejected"}, old["version"])
        except Exception as e:
            logger.warning(f"Could not auto-reject pending plan {old.get('plan_id')}: {e}")

    input_snapshot = {
        "request_ids": [r["request_id"] for r in requests],
        "inventory_count": len(available),
        "algorithm": algorithm,
    }

    if algorithm == "greedy":
        result = greedy_allocate(requests, available)
    elif algorithm == "cp_sat":
        result = cpsat_allocate(requests, available)
        if result.get("solver_status") == "timeout":
            logger.warning("CP-SAT timeout, falling back to greedy")
            result = greedy_allocate(requests, available)
            result["solver_status"] = "fallback_greedy"
    else:
        raise ValidationError(f"Unknown algorithm: {algorithm}")

    plan = plans_repo.create_plan({
        "algorithm": algorithm,
        "solver_status": result.get("solver_status", "feasible"),
        "input_snapshot": input_snapshot,
        "allocations": _enrich_allocations(result.get("allocations", [])),
        "shortages": result.get("shortages", []),
        "objective_metrics": result.get("metrics", {}),
    })

    audit_repo.record_event(
        actor_id=actor_id,
        action="allocation_generated",
        entity_type="allocation_plan",
        entity_id=plan["plan_id"],
        metadata={"algorithm": algorithm, "allocations": len(result.get("allocations", []))},
    )

    return plan


def get_plan(plan_id: str) -> Dict[str, Any]:
    plan = plans_repo.get_plan(plan_id)
    plan["allocations"] = _enrich_allocations(plan.get("allocations") or [])
    return plan


def list_plans(status: Optional[str] = None) -> List[Dict[str, Any]]:
    plans = plans_repo.list_plans(status=status)
    for plan in plans:
        plan["allocations"] = _enrich_allocations(plan.get("allocations") or [])
    return plans


def reject_plan(plan_id: str, actor_id: str) -> Dict[str, Any]:
    plan = plans_repo.get_plan(plan_id)
    if plan["status"] != "pending_approval":
        raise ValidationError(f"Plan in status '{plan['status']}' cannot be rejected.")

    result = plans_repo.update_plan(plan_id, {"status": "rejected"}, plan["version"])

    audit_repo.record_event(
        actor_id=actor_id,
        action="allocation_rejected",
        entity_type="allocation_plan",
        entity_id=plan_id,
    )

    return result
