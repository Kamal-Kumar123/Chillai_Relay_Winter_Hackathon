"""Feature tests: allocation plan generation (greedy + cp_sat)."""
from __future__ import annotations

from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import plans as plans_repo
from app.services import allocation as alloc_service


def _seed_isolated(unique_id: str, qty_inv: int = 10, qty_need: int = 4):
    """Create inventory + request and return a monkeypatch-friendly inventory list."""
    inv = inv_repo.create_inventory({
        "organisation_id": f"org-centre-{unique_id}",
        "category": "sweater",
        "size": "xl",
        "beneficiary_group": "elderly",
        "condition": "new",
        "total_accepted_quantity": qty_inv,
    })
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": f"Need {qty_need} elderly sweaters",
        "requested_items": [
            {
                "category": "sweater",
                "quantity": qty_need,
                "beneficiary_group": "elderly",
                "size": "xl",
            }
        ],
        "beneficiary_group": "elderly",
        "status": "confirmed",
    })
    return inv, req


def test_generate_greedy_plan(unique_id, monkeypatch):
    inv, req = _seed_isolated(f"g-{unique_id}")
    # Isolate from leftover DynamoDB stock
    monkeypatch.setattr(
        "app.services.allocation.inv_repo.get_available_inventory",
        lambda: [inv_repo.get_inventory(inv["inventory_id"])],
    )
    plan = alloc_service.generate_allocation(
        request_ids=[req["request_id"]],
        algorithm="greedy",
        actor_id="coord",
    )
    assert plan["algorithm"] == "greedy"
    assert plan["status"] == "pending_approval"
    total = sum(a["quantity"] for a in plan["allocations"])
    assert total == 4
    assert all(a["inventory_id"] == inv["inventory_id"] for a in plan["allocations"])
    fetched = plans_repo.get_plan(plan["plan_id"])
    assert fetched["plan_id"] == plan["plan_id"]


def test_generate_cpsat_plan(unique_id, monkeypatch):
    inv = inv_repo.create_inventory({
        "organisation_id": f"org-centre-c-{unique_id}",
        "category": "winter_shoes",
        "size": "child_m",
        "beneficiary_group": "child",
        "condition": "new",
        "total_accepted_quantity": 10,
    })
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-c-{unique_id}",
        "original_text": "Need 4 child_m shoes",
        "requested_items": [
            {
                "category": "winter_shoes",
                "quantity": 4,
                "beneficiary_group": "child",
                "size": "child_m",
            }
        ],
        "beneficiary_group": "child",
        "status": "confirmed",
    })
    monkeypatch.setattr(
        "app.services.allocation.inv_repo.get_available_inventory",
        lambda: [inv_repo.get_inventory(inv["inventory_id"])],
    )
    plan = alloc_service.generate_allocation(
        request_ids=[req["request_id"]],
        algorithm="cp_sat",
        actor_id="coord",
    )
    assert plan["status"] == "pending_approval"
    total = sum(a["quantity"] for a in plan["allocations"])
    assert total == 4


def test_generate_detects_shortage(unique_id, monkeypatch):
    inv = inv_repo.create_inventory({
        "organisation_id": f"org-centre-s-{unique_id}",
        "category": "gloves",
        "size": "s",
        "beneficiary_group": "elderly",
        "condition": "good",
        "total_accepted_quantity": 2,
    })
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-s-{unique_id}",
        "original_text": "Need 10 elderly size-s gloves",
        "requested_items": [
            {
                "category": "gloves",
                "quantity": 10,
                "beneficiary_group": "elderly",
                "size": "s",
            }
        ],
        "beneficiary_group": "elderly",
        "status": "confirmed",
    })
    monkeypatch.setattr(
        "app.services.allocation.inv_repo.get_available_inventory",
        lambda: [inv_repo.get_inventory(inv["inventory_id"])],
    )
    plan = alloc_service.generate_allocation(
        request_ids=[req["request_id"]],
        algorithm="greedy",
        actor_id="coord",
    )
    total_all = sum(a["quantity"] for a in plan["allocations"])
    assert total_all == 2
    assert plan.get("shortages")
    assert plan["shortages"][0]["deficit"] == 8


def test_reject_plan(unique_id, monkeypatch):
    inv, req = _seed_isolated(f"r-{unique_id}")
    monkeypatch.setattr(
        "app.services.allocation.inv_repo.get_available_inventory",
        lambda: [inv_repo.get_inventory(inv["inventory_id"])],
    )
    plan = alloc_service.generate_allocation(
        request_ids=[req["request_id"]],
        algorithm="greedy",
        actor_id="coord",
    )
    rejected = alloc_service.reject_plan(plan["plan_id"], "coord")
    assert rejected["status"] == "rejected"
