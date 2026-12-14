"""Unit tests for greedy allocation."""
import pytest
from app.optimisation.greedy import greedy_allocate


def test_basic_allocation():
    requests = [{
        "request_id": "req-1",
        "requested_items": [{"category": "blanket", "quantity": 5, "beneficiary_group": "any"}],
        "beneficiary_group": "any",
        "created_at": "2026-01-01T00:00:00",
    }]
    inventory = [{
        "inventory_id": "inv-1",
        "category": "blanket",
        "beneficiary_group": "any",
        "size": "one_size",
        "condition": "new",
        "available_quantity": 10,
    }]

    result = greedy_allocate(requests, inventory)
    assert result["solver_status"] == "complete"
    assert len(result["allocations"]) == 1
    assert result["allocations"][0]["quantity"] == 5
    assert len(result["shortages"]) == 0


def test_shortage_detection():
    requests = [{
        "request_id": "req-1",
        "requested_items": [{"category": "jacket", "quantity": 20, "beneficiary_group": "adult"}],
        "beneficiary_group": "adult",
        "created_at": "2026-01-01T00:00:00",
    }]
    inventory = [{
        "inventory_id": "inv-1",
        "category": "jacket",
        "beneficiary_group": "adult",
        "size": "l",
        "condition": "new",
        "available_quantity": 5,
    }]

    result = greedy_allocate(requests, inventory)
    assert len(result["shortages"]) == 1
    assert result["shortages"][0]["deficit"] == 15


def test_no_over_allocation():
    requests = [
        {"request_id": "r1", "requested_items": [{"category": "blanket", "quantity": 8, "beneficiary_group": "any"}], "beneficiary_group": "any", "created_at": "2026-01-01T00:00:00"},
        {"request_id": "r2", "requested_items": [{"category": "blanket", "quantity": 8, "beneficiary_group": "any"}], "beneficiary_group": "any", "created_at": "2026-01-02T00:00:00"},
    ]
    inventory = [{
        "inventory_id": "inv-1",
        "category": "blanket",
        "beneficiary_group": "any",
        "size": "one_size",
        "condition": "new",
        "available_quantity": 10,
    }]

    result = greedy_allocate(requests, inventory)
    total = sum(a["quantity"] for a in result["allocations"])
    assert total <= 10
