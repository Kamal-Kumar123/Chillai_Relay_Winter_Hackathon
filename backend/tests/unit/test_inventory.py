"""Unit tests for inventory logic."""
import pytest
from app.schemas.inventory import InventoryCreate
from app.schemas.common import ItemCategory, ItemCondition, BeneficiaryGroup, ItemSize


def test_inventory_create_valid():
    item = InventoryCreate(
        organisation_id="org-1",
        category=ItemCategory.BLANKET,
        total_accepted_quantity=10,
    )
    assert item.total_accepted_quantity == 10
    assert item.condition == ItemCondition.NEW


def test_inventory_create_rejects_damaged():
    with pytest.raises(ValueError, match="Damaged"):
        InventoryCreate(
            organisation_id="org-1",
            category=ItemCategory.BLANKET,
            condition=ItemCondition.DAMAGED,
            total_accepted_quantity=5,
        )


def test_inventory_create_rejects_zero():
    with pytest.raises(ValueError):
        InventoryCreate(
            organisation_id="org-1",
            category=ItemCategory.JACKET,
            total_accepted_quantity=0,
        )


def test_inventory_create_rejects_negative():
    with pytest.raises(ValueError):
        InventoryCreate(
            organisation_id="org-1",
            category=ItemCategory.SOCKS,
            total_accepted_quantity=-5,
        )
