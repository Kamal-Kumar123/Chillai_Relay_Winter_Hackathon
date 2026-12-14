"""Quick debug of allocation."""
import sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.repositories import requests as req_repo
from app.repositories import inventory as inv_repo
from app.optimisation.greedy import greedy_allocate
from app.repositories import plans as plans_repo
from app.repositories import audit as audit_repo

try:
    requests = req_repo.list_requests(status="confirmed")
    print(f"Found {len(requests)} confirmed requests")
    
    available = inv_repo.get_available_inventory()
    print(f"Found {len(available)} available inventory items")
    
    result = greedy_allocate(requests, available)
    print(f"Allocations: {len(result.get('allocations', []))}")
    print(f"Shortages: {len(result.get('shortages', []))}")
    
    plan = plans_repo.create_plan({
        "algorithm": "greedy",
        "solver_status": result.get("solver_status", "feasible"),
        "input_snapshot": {"request_ids": [r["request_id"] for r in requests], "inventory_count": len(available), "algorithm": "greedy"},
        "allocations": result.get("allocations", []),
        "shortages": result.get("shortages", []),
        "objective_metrics": result.get("metrics", {}),
    })
    print(f"Plan created: {plan['plan_id']}")
    
    audit_repo.record_event(
        actor_id="test",
        action="allocation_generated",
        entity_type="allocation_plan",
        entity_id=plan["plan_id"],
        metadata={"algorithm": "greedy", "allocations": len(result.get("allocations", []))},
    )
    print("Audit event recorded")
    print("SUCCESS!")
except Exception as e:
    traceback.print_exc()
