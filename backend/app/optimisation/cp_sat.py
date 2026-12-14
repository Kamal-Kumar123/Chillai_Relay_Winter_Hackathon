"""CP-SAT optimiser using Google OR-Tools."""
from __future__ import annotations

from typing import Any, Dict, List

from app.core.config import settings
from app.core.logging import logger
from app.optimisation.compatibility import check_compatibility
from app.services.risk import (
    assess_vulnerability,
    assess_deadline_urgency,
    assess_shortage_severity,
    calculate_priority_score,
)


def cpsat_allocate(
    requests: List[Dict[str, Any]],
    inventory: List[Dict[str, Any]],
    weather_severity: float = 0.0,
) -> Dict[str, Any]:
    try:
        from ortools.sat.python import cp_model
    except ImportError:
        logger.warning("OR-Tools not available, falling back to greedy")
        from app.optimisation.greedy import greedy_allocate
        result = greedy_allocate(requests, inventory, weather_severity)
        result["solver_status"] = "fallback_greedy_no_ortools"
        return result

    model = cp_model.CpModel()

    demand_items = []
    for req in requests:
        total_req = sum(it.get("quantity", 0) for it in req.get("requested_items", []))
        total_avail = 0
        for inv in inventory:
            for it in req.get("requested_items", []):
                if check_compatibility(inv, it):
                    total_avail += inv.get("available_quantity", 0)

        priority = calculate_priority_score(
            weather_severity=weather_severity,
            vulnerability=assess_vulnerability(req.get("beneficiary_group", "any")),
            deadline_urgency=assess_deadline_urgency(req.get("deadline")),
            shortage_severity=assess_shortage_severity(total_req, total_avail),
        )
        for item in req.get("requested_items", []):
            demand_items.append({
                "request_id": req["request_id"],
                "category": item.get("category"),
                "quantity": item.get("quantity", 0),
                "beneficiary_group": item.get("beneficiary_group", req.get("beneficiary_group", "any")),
                "size": item.get("size"),
                "priority": int(priority["priority_score"] * 10),
            })

    variables = {}
    for d_idx, demand in enumerate(demand_items):
        for inv in inventory:
            if check_compatibility(inv, demand):
                key = (d_idx, inv["inventory_id"])
                max_val = min(demand["quantity"], inv.get("available_quantity", 0))
                variables[key] = model.NewIntVar(0, max_val, f"alloc_{d_idx}_{inv['inventory_id']}")

    for inv in inventory:
        inv_vars = [variables[k] for k in variables if k[1] == inv["inventory_id"]]
        if inv_vars:
            model.Add(sum(inv_vars) <= inv.get("available_quantity", 0))

    for d_idx, demand in enumerate(demand_items):
        d_vars = [variables[k] for k in variables if k[0] == d_idx]
        if d_vars:
            model.Add(sum(d_vars) <= demand["quantity"])

    objective_terms = []
    for key, var in variables.items():
        d_idx = key[0]
        priority = demand_items[d_idx]["priority"]
        objective_terms.append(var * max(priority, 1))

    if objective_terms:
        model.Maximize(sum(objective_terms))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = settings.OPTIMISER_TIMEOUT_SECONDS

    status = solver.Solve(model)

    status_map = {
        cp_model.OPTIMAL: "optimal",
        cp_model.FEASIBLE: "feasible",
        cp_model.INFEASIBLE: "infeasible",
        cp_model.MODEL_INVALID: "invalid",
    }
    solver_status = status_map.get(status, "timeout")

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        logger.warning(f"CP-SAT status: {solver_status}, falling back to greedy")
        from app.optimisation.greedy import greedy_allocate
        result = greedy_allocate(requests, inventory, weather_severity)
        result["solver_status"] = f"fallback_greedy_{solver_status}"
        return result

    allocations = []
    total_allocated = 0
    for key, var in variables.items():
        val = solver.Value(var)
        if val > 0:
            d_idx, inv_id = key
            demand = demand_items[d_idx]
            inv_item = next(i for i in inventory if i["inventory_id"] == inv_id)
            allocations.append({
                "inventory_id": inv_id,
                "request_id": demand["request_id"],
                "category": demand["category"],
                "quantity": val,
                "size": inv_item.get("size"),
                "beneficiary_group": inv_item.get("beneficiary_group"),
            })
            total_allocated += val

    shortages = []
    for d_idx, demand in enumerate(demand_items):
        d_vars = [variables[k] for k in variables if k[0] == d_idx]
        allocated = sum(solver.Value(v) for v in d_vars) if d_vars else 0
        if allocated < demand["quantity"]:
            shortages.append({
                "request_id": demand["request_id"],
                "category": demand["category"],
                "needed": demand["quantity"],
                "allocated": allocated,
                "deficit": demand["quantity"] - allocated,
            })

    return {
        "allocations": allocations,
        "shortages": shortages,
        "solver_status": solver_status,
        "metrics": {
            "total_allocated": total_allocated,
            "total_shortages": len(shortages),
            "requests_processed": len(requests),
            "algorithm": "cp_sat",
            "objective_value": int(solver.ObjectiveValue()) if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) else 0,
        },
    }
