"""Analytics service."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import assignments as asgn_repo
from app.repositories import plans as plans_repo
from app.repositories import replanning as replan_repo
from app.repositories import audit as audit_repo
from app.services.kits import KIT_TEMPLATES, calculate_feasibility


def _qty(v: Any) -> int:
    try:
        n = int(v or 0)
    except (TypeError, ValueError):
        return 0
    return max(0, n)


def _kits_possible_from_inventory(inventory: List[Dict[str, Any]]) -> int:
    """Kit capacity from a filtered inventory slice (per-org dashboard)."""
    available_by_cat: Dict[str, int] = {}
    for inv in inventory:
        if inv.get("condition") == "damaged":
            continue
        aq = _qty(inv.get("available_quantity"))
        if aq <= 0:
            continue
        cat = inv.get("category") or "unknown"
        available_by_cat[cat] = available_by_cat.get(cat, 0) + aq

    total = 0
    for tmpl in KIT_TEMPLATES.values():
        min_kits = float("inf")
        for kit_item in tmpl.get("items") or []:
            cat = kit_item["category"]
            need = max(1, int(kit_item.get("quantity_per_kit") or 1))
            have = available_by_cat.get(cat, 0)
            min_kits = min(min_kits, have // need)
        if min_kits != float("inf") and min_kits > 0:
            total += int(min_kits)
    return total


def get_overview(organisation_id: Optional[str] = None) -> Dict[str, Any]:
    """If organisation_id set (NGO / collection centre), inventory metrics are tenant-scoped."""
    inventory = inv_repo.list_inventory(organisation_id=organisation_id)
    centre_scoped = bool(
        organisation_id
        and not str(organisation_id).startswith("org-ngo")
        and organisation_id != "org-coord-1"
    )
    if organisation_id and str(organisation_id).startswith("org-ngo"):
        requests = req_repo.list_requests(organisation_id=organisation_id)
    elif centre_scoped:
        # Collection centre: own stock only — don't inherit other hubs' donations or NGO demand
        requests = []
    else:
        requests = req_repo.list_requests()

    assignments = [] if centre_scoped else asgn_repo.list_assignments()
    proposals = [] if centre_scoped else replan_repo.list_proposals()

    total_accepted = sum(_qty(i.get("total_accepted_quantity")) for i in inventory)
    available = sum(_qty(i.get("available_quantity")) for i in inventory)
    reserved = sum(_qty(i.get("reserved_quantity")) for i in inventory)
    dispatched = sum(_qty(i.get("dispatched_quantity")) for i in inventory)
    delivered = sum(_qty(i.get("delivered_quantity")) for i in inventory)

    if organisation_id:
        kits_possible = _kits_possible_from_inventory(inventory)
    else:
        kit_feasibility = calculate_feasibility()
        kits_possible = kit_feasibility.get("total_kits_possible", 0)

    total_requested = 0
    total_allocated = 0
    total_fulfilled = 0
    for req in requests:
        for item in req.get("requested_items", []):
            total_requested += item.get("quantity", 0)
        for cat, qty in req.get("allocated_quantities", {}).items():
            if isinstance(qty, dict):
                total_allocated += qty.get("amount", 0)
            else:
                total_allocated += qty
        for cat, qty in req.get("fulfilled_quantities", {}).items():
            if isinstance(qty, dict):
                total_fulfilled += qty.get("amount", 0)
            else:
                total_fulfilled += qty

    pending_deliveries = len([a for a in assignments if a["status"] in ("open", "claimed", "picked_up")])
    confirmed_deliveries = len([a for a in assignments if a["status"] == "receipt_confirmed"])
    weather_events = len([p for p in proposals if p.get("status") in ("pending", "approved")])

    demand_pct = round(total_allocated / total_requested * 100, 1) if total_requested > 0 else 0
    util_pct = round((total_accepted - available) / total_accepted * 100, 1) if total_accepted > 0 else 0

    conflicts = len(audit_repo.list_events("assignment"))

    return {
        "total_accepted_donations": total_accepted,
        "available_resources": available,
        "reserved_resources": reserved,
        "dispatched_resources": dispatched,
        "delivered_resources": delivered,
        "complete_kits_allocated": kits_possible,
        "complete_kits_delivered": 0,
        "standalone_needs_fulfilled": total_fulfilled,
        "remaining_shortages": max(0, total_requested - total_allocated),
        "demand_fulfilment_pct": demand_pct,
        "priority_weighted_fulfilment": demand_pct * 0.9,
        "inventory_utilisation_pct": util_pct,
        "pending_deliveries": pending_deliveries,
        "confirmed_deliveries": confirmed_deliveries,
        "prevented_conflicts": conflicts,
        "weather_replanning_events": weather_events,
    }


def get_fulfilment() -> Dict[str, Any]:
    inventory = inv_repo.list_inventory()
    requests = req_repo.list_requests()

    by_category = {}
    for inv in inventory:
        cat = inv.get("category", "unknown")
        if cat not in by_category:
            by_category[cat] = {"category": cat, "requested": 0, "allocated": 0, "delivered": 0}
        by_category[cat]["allocated"] += inv.get("reserved_quantity", 0) + inv.get("dispatched_quantity", 0)
        by_category[cat]["delivered"] += inv.get("delivered_quantity", 0)

    for req in requests:
        for item in req.get("requested_items", []):
            cat = item.get("category", "unknown")
            if cat not in by_category:
                by_category[cat] = {"category": cat, "requested": 0, "allocated": 0, "delivered": 0}
            by_category[cat]["requested"] += item.get("quantity", 0)

    return {
        "by_category": list(by_category.values()),
        "by_organisation": [],
    }


def run_benchmark() -> Dict[str, Any]:
    from app.optimisation.greedy import greedy_allocate
    from app.optimisation.cp_sat import cpsat_allocate

    requests = req_repo.list_requests(status="confirmed")
    available = inv_repo.get_available_inventory()

    if not requests or not available:
        return {
            "greedy": {"status": "no_data"},
            "cp_sat": {"status": "no_data"},
            "comparison": {},
        }

    import time

    start = time.time()
    greedy_result = greedy_allocate(requests, available)
    greedy_time = time.time() - start

    start = time.time()
    cpsat_result = cpsat_allocate(requests, available)
    cpsat_time = time.time() - start

    greedy_total = sum(a.get("quantity", 0) for a in greedy_result.get("allocations", []))
    cpsat_total = sum(a.get("quantity", 0) for a in cpsat_result.get("allocations", []))

    return {
        "greedy": {
            "total_allocated": greedy_total,
            "shortages": len(greedy_result.get("shortages", [])),
            "time_ms": round(greedy_time * 1000, 2),
            "status": greedy_result.get("solver_status", "complete"),
        },
        "cp_sat": {
            "total_allocated": cpsat_total,
            "shortages": len(cpsat_result.get("shortages", [])),
            "time_ms": round(cpsat_time * 1000, 2),
            "status": cpsat_result.get("solver_status", "unknown"),
        },
        "comparison": {
            "improvement_pct": round((cpsat_total - greedy_total) / max(greedy_total, 1) * 100, 2),
            "greedy_allocated": greedy_total,
            "cpsat_allocated": cpsat_total,
        },
    }
