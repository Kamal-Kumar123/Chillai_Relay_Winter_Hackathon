"""
Integrated pipeline test:

Inventory → Confirm Request → Generate Allocation → Approve (atomic)
→ Volunteer Claim → Pickup → Deliver → Confirm Receipt

Asserts inventory quantity transitions at every stage.
"""
from __future__ import annotations

import pytest

from app.core.errors import AssignmentAlreadyClaimedError
from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import assignments as asgn_repo
from app.services import allocation as alloc_service
from app.services import reservation as res_service
from app.services import volunteers as vol_service


@pytest.fixture
def pipeline_seed(unique_id, monkeypatch):
    """Seed inventory + request; isolate allocator to only this stock."""
    shoes = inv_repo.create_inventory({
        "organisation_id": f"org-centre-{unique_id}",
        "category": "winter_shoes",
        "size": "child_l",
        "beneficiary_group": "child",
        "condition": "new",
        "total_accepted_quantity": 8,
    })
    caps = inv_repo.create_inventory({
        "organisation_id": f"org-centre-{unique_id}",
        "category": "winter_cap",
        "size": "one_size",
        "beneficiary_group": "child",
        "condition": "new",
        "total_accepted_quantity": 8,
    })
    request = req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": f"Pipeline test {unique_id}: 4 child shoes and 3 caps",
        "requested_items": [
            {
                "category": "winter_shoes",
                "quantity": 4,
                "beneficiary_group": "child",
                "size": "child_l",
            },
            {
                "category": "winter_cap",
                "quantity": 3,
                "beneficiary_group": "child",
                "size": None,
            },
        ],
        "beneficiary_group": "child",
        "status": "confirmed",
    })

    def only_our_inventory():
        return [
            inv_repo.get_inventory(shoes["inventory_id"]),
            inv_repo.get_inventory(caps["inventory_id"]),
        ]

    monkeypatch.setattr(
        "app.services.allocation.inv_repo.get_available_inventory",
        only_our_inventory,
    )

    return {
        "shoes": shoes,
        "caps": caps,
        "request": request,
        "unique_id": unique_id,
    }


def _qty_from_plan(plan, inventory_id: str) -> int:
    return sum(
        a["quantity"]
        for a in plan.get("allocations", [])
        if a["inventory_id"] == inventory_id
    )


def test_end_to_end_relief_pipeline(pipeline_seed):
    shoes = pipeline_seed["shoes"]
    caps = pipeline_seed["caps"]
    request = pipeline_seed["request"]
    vol_id = f"vol-pipeline-{pipeline_seed['unique_id']}"

    # --- 1. Generate allocation ---
    plan = alloc_service.generate_allocation(
        request_ids=[request["request_id"]],
        algorithm="greedy",
        actor_id="test-coordinator",
    )
    assert plan["status"] == "pending_approval"
    assert plan["allocations"]

    shoes_planned = _qty_from_plan(plan, shoes["inventory_id"])
    caps_planned = _qty_from_plan(plan, caps["inventory_id"])
    assert shoes_planned == 4
    assert caps_planned == 3

    # --- 2. Approve (atomic reserve) ---
    approval = res_service.approve_allocation(
        plan_id=plan["plan_id"],
        actor_id="test-coordinator",
        idempotency_key=f"idem-pipe-{pipeline_seed['unique_id']}",
    )
    assert approval["status"] == "approved"
    assert approval["assignments_created"] >= 1
    assignment_ids = approval["assignment_ids"]

    shoes_after = inv_repo.get_inventory(shoes["inventory_id"])
    caps_after = inv_repo.get_inventory(caps["inventory_id"])
    assert shoes_after["available_quantity"] == 8 - shoes_planned
    assert shoes_after["reserved_quantity"] == shoes_planned
    assert caps_after["available_quantity"] == 8 - caps_planned
    assert caps_after["reserved_quantity"] == caps_planned

    req_after = req_repo.get_request(request["request_id"])
    assert req_after["status"] in ("fully_allocated", "partially_allocated")

    # --- 3. Claim ---
    asgn_id = assignment_ids[0]
    claimed = vol_service.claim_assignment(asgn_id, vol_id)
    assert claimed["status"] == "claimed"
    assert claimed["volunteer_id"] == vol_id

    with pytest.raises(AssignmentAlreadyClaimedError):
        vol_service.claim_assignment(asgn_id, "another-volunteer")

    # --- 4. Pickup: reserved → dispatched ---
    picked = vol_service.pickup_assignment(asgn_id, vol_id)
    assert picked["status"] == "picked_up"

    assignment = asgn_repo.get_assignment(asgn_id)
    for item in assignment["items"]:
        inv = inv_repo.get_inventory(item["inventory_id"])
        assert inv["dispatched_quantity"] >= item["quantity"]
        assert inv["reserved_quantity"] >= 0

    # --- 5. Deliver ---
    delivered = vol_service.deliver_assignment(asgn_id, vol_id)
    assert delivered["status"] == "delivered"

    # --- 6. Confirm receipt: dispatched → delivered ---
    confirmed = vol_service.confirm_receipt(asgn_id, actor_id="test-ngo")
    assert confirmed["status"] == "receipt_confirmed"

    for item in assignment["items"]:
        inv = inv_repo.get_inventory(item["inventory_id"])
        assert inv["delivered_quantity"] >= item["quantity"]

    req_final = req_repo.get_request(request["request_id"])
    assert sum(req_final.get("fulfilled_quantities", {}).values()) >= 1


def test_cancel_assignment_releases_inventory(pipeline_seed):
    shoes = pipeline_seed["shoes"]
    request = pipeline_seed["request"]

    plan = alloc_service.generate_allocation(
        request_ids=[request["request_id"]],
        algorithm="greedy",
        actor_id="coord",
    )
    shoes_planned = _qty_from_plan(plan, shoes["inventory_id"])
    assert shoes_planned > 0

    approval = res_service.approve_allocation(plan["plan_id"], "coord")
    asgn_id = approval["assignment_ids"][0]

    before = inv_repo.get_inventory(shoes["inventory_id"])
    assert before["reserved_quantity"] == shoes_planned
    assert before["available_quantity"] == 8 - shoes_planned

    cancelled = vol_service.cancel_assignment(asgn_id, "coord")
    assert cancelled["status"] == "cancelled"

    after = inv_repo.get_inventory(shoes["inventory_id"])
    assignment_shoes_qty = sum(
        i["quantity"]
        for i in asgn_repo.get_assignment(asgn_id).get("items", [])
        if i["inventory_id"] == shoes["inventory_id"]
    )
    assert after["available_quantity"] == before["available_quantity"] + assignment_shoes_qty
    assert after["reserved_quantity"] == before["reserved_quantity"] - assignment_shoes_qty
