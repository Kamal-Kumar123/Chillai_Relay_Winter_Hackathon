"""Inventory routes."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user, require_role
from app.schemas.inventory import (
    InventoryCreate,
    InventoryListResponse,
    InventoryResponse,
    InventorySummary,
    InventoryUpdate,
    InventoryWithdraw,
)
from app.services import inventory as inv_service

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("", response_model=InventoryListResponse)
async def list_inventory(
    organisation_id: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    location_name: Optional[str] = Query(None),
    user: CurrentUser = Depends(get_current_user),
):
    items = inv_service.list_inventory_items(
        organisation_id=organisation_id,
        category=category,
        location_name=location_name,
    )
    # Backfill missing location fields for older rows
    normalised = []
    for i in items:
        normalised.append({
            **i,
            "centre_name": i.get("centre_name") or "",
            "location_name": i.get("location_name") or "",
            "donor_name": i.get("donor_name") or "",
        })
    return InventoryListResponse(
        items=[InventoryResponse(**i) for i in normalised],
        count=len(normalised),
    )


@router.post("", response_model=InventoryResponse, status_code=201)
async def create_inventory(
    body: InventoryCreate,
    user: CurrentUser = Depends(require_role("collection_centre", "coordinator")),
):
    item = inv_service.create_inventory_item(body.model_dump(), user.user_id)
    return _as_inventory_response(item)


@router.get("/summary", response_model=InventorySummary)
async def inventory_summary(user: CurrentUser = Depends(get_current_user)):
    return InventorySummary(**inv_service.get_inventory_summary())


def _as_inventory_response(item: dict) -> InventoryResponse:
    return InventoryResponse(
        **{
            **item,
            "centre_name": item.get("centre_name") or "",
            "location_name": item.get("location_name") or "",
            "donor_name": item.get("donor_name") or "",
        }
    )


@router.get("/{inventory_id}", response_model=InventoryResponse)
async def get_inventory(
    inventory_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    item = inv_service.get_inventory_item(inventory_id)
    return _as_inventory_response(item)


@router.patch("/{inventory_id}", response_model=InventoryResponse)
async def update_inventory(
    inventory_id: str,
    body: InventoryUpdate,
    user: CurrentUser = Depends(require_role("collection_centre", "coordinator")),
):
    updates = body.model_dump(exclude_none=True)
    item = inv_service.update_inventory_item(inventory_id, updates, user.user_id)
    return _as_inventory_response(item)


@router.post("/{inventory_id}/withdraw", response_model=InventoryResponse)
async def withdraw_inventory(
    inventory_id: str,
    body: InventoryWithdraw,
    user: CurrentUser = Depends(require_role("collection_centre", "coordinator")),
):
    item = inv_service.withdraw_inventory_item(
        inventory_id, body.quantity, body.reason, user.user_id
    )
    return _as_inventory_response(item)
