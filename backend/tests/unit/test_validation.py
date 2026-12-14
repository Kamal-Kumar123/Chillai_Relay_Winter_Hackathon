"""Unit tests for allocation validation."""
import pytest
from app.optimisation.validation import validate_allocation


def test_valid_allocation():
    result = validate_allocation(
        allocations=[{"inventory_id": "inv-1", "request_id": "req-1", "category": "blanket", "quantity": 5}],
        inventory=[{"inventory_id": "inv-1", "available_quantity": 10, "category": "blanket"}],
        requests=[{"request_id": "req-1", "requested_items": [{"category": "blanket", "quantity": 5}]}],
    )
    assert result["valid"] is True


def test_over_allocation():
    result = validate_allocation(
        allocations=[{"inventory_id": "inv-1", "request_id": "req-1", "category": "blanket", "quantity": 15}],
        inventory=[{"inventory_id": "inv-1", "available_quantity": 10, "category": "blanket"}],
        requests=[{"request_id": "req-1", "requested_items": [{"category": "blanket", "quantity": 15}]}],
    )
    assert result["valid"] is False


def test_negative_quantity():
    result = validate_allocation(
        allocations=[{"inventory_id": "inv-1", "request_id": "req-1", "category": "blanket", "quantity": -1}],
        inventory=[{"inventory_id": "inv-1", "available_quantity": 10}],
        requests=[{"request_id": "req-1", "requested_items": []}],
    )
    assert result["valid"] is False
