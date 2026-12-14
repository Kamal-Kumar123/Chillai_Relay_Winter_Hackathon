"""Feature tests: CP-SAT optimiser (falls back to greedy if OR-Tools missing)."""
from app.optimisation.cp_sat import cpsat_allocate
from app.optimisation.validation import validate_allocation


def _inv(inv_id, category, qty, group="any", size="one_size"):
    return {
        "inventory_id": inv_id,
        "category": category,
        "available_quantity": qty,
        "beneficiary_group": group,
        "size": size,
        "condition": "new",
    }


def _req(req_id, items, group="any"):
    return {
        "request_id": req_id,
        "beneficiary_group": group,
        "requested_items": items,
        "deadline": None,
        "created_at": "2026-01-01T00:00:00+00:00",
    }


def test_cpsat_basic_allocation():
    requests = [
        _req("r1", [{"category": "blanket", "quantity": 5, "beneficiary_group": "any"}]),
    ]
    inventory = [_inv("i1", "blanket", 10)]
    result = cpsat_allocate(requests, inventory)
    assert result["allocations"]
    total = sum(a["quantity"] for a in result["allocations"])
    assert total == 5
    assert validate_allocation(result["allocations"], inventory, requests)["valid"] is True


def test_cpsat_respects_inventory_cap():
    requests = [
        _req("r1", [{"category": "jacket", "quantity": 20, "beneficiary_group": "adult", "size": "m"}]),
    ]
    inventory = [_inv("i1", "jacket", 7, group="adult", size="m")]
    result = cpsat_allocate(requests, inventory)
    total = sum(a["quantity"] for a in result["allocations"])
    assert total <= 7
    assert any(s["deficit"] > 0 for s in result.get("shortages", [])) or total < 20


def test_cpsat_no_over_allocation():
    requests = [
        _req("r1", [{"category": "socks", "quantity": 8, "beneficiary_group": "any"}]),
        _req("r2", [{"category": "socks", "quantity": 8, "beneficiary_group": "any"}]),
    ]
    inventory = [_inv("i1", "socks", 10)]
    result = cpsat_allocate(requests, inventory)
    by_inv = {}
    for a in result["allocations"]:
        by_inv[a["inventory_id"]] = by_inv.get(a["inventory_id"], 0) + a["quantity"]
    assert by_inv.get("i1", 0) <= 10
