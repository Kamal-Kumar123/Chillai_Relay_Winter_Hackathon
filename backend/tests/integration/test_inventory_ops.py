"""Feature tests: inventory CRUD + withdraw against DynamoDB Local."""
import pytest
from app.core.errors import ValidationError
from app.repositories import inventory as inv_repo


def test_create_and_get_inventory(unique_id):
    created = inv_repo.create_inventory({
        "organisation_id": f"org-{unique_id}",
        "category": "sweater",
        "size": "l",
        "beneficiary_group": "adult",
        "condition": "new",
        "total_accepted_quantity": 12,
    })
    assert created["available_quantity"] == 12
    assert created["reserved_quantity"] == 0
    assert created["version"] == 1

    fetched = inv_repo.get_inventory(created["inventory_id"])
    assert fetched["category"] == "sweater"
    assert fetched["available_quantity"] == 12


def test_withdraw_reduces_available(sample_inventory):
    before = sample_inventory["available_quantity"]
    updated = inv_repo.withdraw_inventory(
        sample_inventory["inventory_id"],
        quantity=5,
        expected_version=sample_inventory["version"],
    )
    assert updated["available_quantity"] == before - 5
    assert updated["withdrawn_quantity"] == 5
    assert updated["version"] == sample_inventory["version"] + 1


def test_withdraw_rejects_overdraw(sample_inventory):
    with pytest.raises(ValidationError):
        inv_repo.withdraw_inventory(
            sample_inventory["inventory_id"],
            quantity=sample_inventory["available_quantity"] + 50,
            expected_version=sample_inventory["version"],
        )


def test_get_available_excludes_zero(unique_id):
    item = inv_repo.create_inventory({
        "organisation_id": f"org-{unique_id}",
        "category": "gloves",
        "size": "one_size",
        "beneficiary_group": "any",
        "condition": "new",
        "total_accepted_quantity": 3,
    })
    inv_repo.withdraw_inventory(item["inventory_id"], 3, item["version"])
    available = inv_repo.get_available_inventory()
    ids = {i["inventory_id"] for i in available}
    assert item["inventory_id"] not in ids
