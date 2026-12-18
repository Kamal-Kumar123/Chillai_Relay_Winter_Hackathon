"""Inventory routes."""
from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from app.core.errors import ForbiddenError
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
from app.services import receipt_share as receipt_share_service

router = APIRouter(prefix="/inventory", tags=["inventory"])


class ReceiptShareBody(BaseModel):
    channel: str = Field(..., description="email | whatsapp_sms")
    phone: Optional[str] = None
    email: Optional[str] = None
    receipt: Dict[str, Any]


def _assert_centre_owns_item(user: CurrentUser, item: dict) -> None:
    """Collection centres may only touch their own stock. Coordinator sees all."""
    if user.role == "collection_centre" and item.get("organisation_id") != user.organisation_id:
        raise ForbiddenError("This inventory belongs to another collection centre.")


@router.get("", response_model=InventoryListResponse)
async def list_inventory(
    organisation_id: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    location_name: Optional[str] = Query(None),
    user: CurrentUser = Depends(get_current_user),
):
    # Centre: hard-scope to own org (ignore client-supplied organisation_id)
    if user.role == "collection_centre":
        organisation_id = user.organisation_id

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
    data = body.model_dump()
    # Centre always writes under their own org — cannot spoof another centre
    if user.role == "collection_centre":
        data["organisation_id"] = user.organisation_id
    item = inv_service.create_inventory_item(data, user.user_id)
    return _as_inventory_response(item)


@router.get("/summary", response_model=InventorySummary)
async def inventory_summary(user: CurrentUser = Depends(get_current_user)):
    org_id = user.organisation_id if user.role == "collection_centre" else None
    return InventorySummary(**inv_service.get_inventory_summary(organisation_id=org_id))


@router.post("/receipt/share")
async def share_donation_receipt(
    body: ReceiptShareBody,
    user: CurrentUser = Depends(require_role("collection_centre", "coordinator")),
):
    """One-click receipt delivery (EmailJS / Fast2SMS) — no Outlook or SMS app."""
    return await receipt_share_service.share_receipt(
        channel=body.channel,
        phone=body.phone,
        email=body.email,
        receipt=body.receipt,
    )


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
    _assert_centre_owns_item(user, item)
    return _as_inventory_response(item)


@router.patch("/{inventory_id}", response_model=InventoryResponse)
async def update_inventory(
    inventory_id: str,
    body: InventoryUpdate,
    user: CurrentUser = Depends(require_role("collection_centre", "coordinator")),
):
    current = inv_service.get_inventory_item(inventory_id)
    _assert_centre_owns_item(user, current)
    updates = body.model_dump(exclude_none=True)
    if user.role == "collection_centre":
        updates.pop("organisation_id", None)
    item = inv_service.update_inventory_item(inventory_id, updates, user.user_id)
    return _as_inventory_response(item)


@router.post("/{inventory_id}/withdraw", response_model=InventoryResponse)
async def withdraw_inventory(
    inventory_id: str,
    body: InventoryWithdraw,
    user: CurrentUser = Depends(require_role("collection_centre", "coordinator")),
):
    current = inv_service.get_inventory_item(inventory_id)
    _assert_centre_owns_item(user, current)
    item = inv_service.withdraw_inventory_item(
        inventory_id, body.quantity, body.reason, user.user_id
    )
    return _as_inventory_response(item)
