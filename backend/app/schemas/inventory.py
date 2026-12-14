"""Inventory schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import BeneficiaryGroup, ItemCategory, ItemCondition, ItemSize


class InventoryCreate(BaseModel):
    organisation_id: str
    category: ItemCategory
    size: ItemSize = ItemSize.ONE_SIZE
    beneficiary_group: BeneficiaryGroup = BeneficiaryGroup.ANY
    condition: ItemCondition = ItemCondition.NEW
    total_accepted_quantity: int = Field(ge=1)

    @field_validator("condition")
    @classmethod
    def reject_damaged(cls, v):
        if v == ItemCondition.DAMAGED:
            raise ValueError("Damaged items cannot be accepted for allocation.")
        return v


class InventoryUpdate(BaseModel):
    size: Optional[ItemSize] = None
    beneficiary_group: Optional[BeneficiaryGroup] = None
    condition: Optional[ItemCondition] = None
    total_accepted_quantity: Optional[int] = Field(None, ge=0)


class InventoryWithdraw(BaseModel):
    quantity: int = Field(ge=1)
    reason: str = Field(min_length=1, max_length=500)


class InventoryResponse(BaseModel):
    inventory_id: str
    organisation_id: str
    category: str
    size: str
    beneficiary_group: str
    condition: str
    total_accepted_quantity: int
    available_quantity: int
    reserved_quantity: int
    dispatched_quantity: int
    delivered_quantity: int
    withdrawn_quantity: int
    version: int
    created_at: str
    updated_at: str


class InventoryListResponse(BaseModel):
    items: List[InventoryResponse]
    count: int


class InventorySummary(BaseModel):
    total_items: int
    total_available: int
    total_reserved: int
    total_dispatched: int
    total_delivered: int
    by_category: Dict[str, int]
    by_beneficiary_group: Dict[str, int]
