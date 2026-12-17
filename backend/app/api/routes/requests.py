"""Relief request routes."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user, require_role
from app.schemas.requests import (
    ExtractionRequest,
    ExtractionResponse,
    ReliefRequestCreate,
    ReliefRequestListResponse,
    ReliefRequestResponse,
    ReliefRequestUpdate,
)
from app.services import requests as req_service
from app.ai.extraction import extract_relief_needs

router = APIRouter(prefix="/requests", tags=["requests"])


@router.post("/extract", response_model=ExtractionResponse)
async def extract_requirements(
    body: ExtractionRequest,
    user: CurrentUser = Depends(require_role("ngo", "coordinator")),
):
    result = await extract_relief_needs(body.text)
    return ExtractionResponse(**result)


@router.post("", response_model=ReliefRequestResponse, status_code=201)
async def create_request(
    body: ReliefRequestCreate,
    user: CurrentUser = Depends(require_role("ngo", "coordinator")),
):
    data = body.model_dump()
    data["requested_items"] = [item.model_dump() if hasattr(item, 'model_dump') else item for item in data.get("requested_items", [])]
    data["requested_kits"] = [kit.model_dump() if hasattr(kit, 'model_dump') else kit for kit in data.get("requested_kits", [])]
    request = req_service.create_relief_request(data, user.user_id)
    return ReliefRequestResponse(
        **{
            **request,
            "destination": request.get("destination"),
            "notes": request.get("notes"),
        }
    )


@router.get("", response_model=ReliefRequestListResponse)
async def list_requests(
    organisation_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    user: CurrentUser = Depends(get_current_user),
):
    requests = req_service.list_relief_requests(
        organisation_id=organisation_id, status=status
    )
    return ReliefRequestListResponse(
        items=[ReliefRequestResponse(**r) for r in requests],
        count=len(requests),
    )


@router.get("/{request_id}", response_model=ReliefRequestResponse)
async def get_request(
    request_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    req = req_service.get_relief_request(request_id)
    return ReliefRequestResponse(**req)


@router.patch("/{request_id}", response_model=ReliefRequestResponse)
async def update_request(
    request_id: str,
    body: ReliefRequestUpdate,
    user: CurrentUser = Depends(require_role("ngo", "coordinator")),
):
    updates = body.model_dump(exclude_none=True)
    if "requested_items" in updates:
        updates["requested_items"] = [
            item.model_dump() if hasattr(item, 'model_dump') else item
            for item in updates["requested_items"]
        ]
    req = req_service.update_relief_request(request_id, updates, user.user_id)
    return ReliefRequestResponse(**req)


@router.post("/{request_id}/confirm", response_model=ReliefRequestResponse)
async def confirm_request(
    request_id: str,
    user: CurrentUser = Depends(require_role("ngo", "coordinator")),
):
    req = req_service.confirm_request(request_id, user.user_id)
    return ReliefRequestResponse(**req)


@router.post("/{request_id}/cancel", response_model=ReliefRequestResponse)
async def cancel_request(
    request_id: str,
    user: CurrentUser = Depends(require_role("ngo", "coordinator")),
):
    req = req_service.cancel_request(request_id, user.user_id)
    return ReliefRequestResponse(**req)
