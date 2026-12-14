"""Feature test: idempotent allocation approval."""
from __future__ import annotations

from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import idempotency as idem_repo
from app.services import allocation as alloc_service
from app.services import reservation as res_service


def test_idempotency_key_replay_does_not_double_reserve(unique_id, monkeypatch):
    inv = inv_repo.create_inventory({
        "organisation_id": f"org-centre-{unique_id}",
        "category": "gloves",
        "size": "one_size",
        "beneficiary_group": "any",
        "condition": "new",
        "total_accepted_quantity": 6,
    })
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": "Need 2 gloves",
        "requested_items": [
            {"category": "gloves", "quantity": 2, "beneficiary_group": "any", "size": None},
        ],
        "beneficiary_group": "any",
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
    key = f"idem-approve-{unique_id}"

    first = res_service.approve_allocation(plan["plan_id"], "coord", idempotency_key=key)
    assert first["status"] == "approved"

    after_first = inv_repo.get_inventory(inv["inventory_id"])
    reserved_once = after_first["reserved_quantity"]

    # Replay same key — must not reserve again
    second = res_service.approve_allocation(plan["plan_id"], "coord", idempotency_key=key)
    assert second["status"] == "already_processed"

    after_second = inv_repo.get_inventory(inv["inventory_id"])
    assert after_second["reserved_quantity"] == reserved_once
    assert after_second["available_quantity"] == after_first["available_quantity"]


def test_idempotency_record_roundtrip(unique_id):
    key = f"idem-roundtrip-{unique_id}"
    assert idem_repo.check_idempotency(key) is None

    idem_repo.record_idempotency(
        idempotency_id=key,
        actor_id="tester",
        operation="test_op",
        request_hash=idem_repo.compute_request_hash({"x": 1}),
        result_reference="ref-1",
    )
    found = idem_repo.check_idempotency(key)
    assert found is not None
    assert found["result_reference"] == "ref-1"
    assert found["operation"] == "test_op"
