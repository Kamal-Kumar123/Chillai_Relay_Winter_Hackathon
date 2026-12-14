"""Kit template routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user
from app.schemas.kits import KitCalculateRequest, KitCalculateResponse
from app.services import kits as kits_service

router = APIRouter(prefix="/kits", tags=["kits"])


@router.get("/templates")
async def get_templates(user: CurrentUser = Depends(get_current_user)):
    return kits_service.get_templates()


@router.post("/calculate", response_model=KitCalculateResponse)
async def calculate_kits(
    body: KitCalculateRequest,
    user: CurrentUser = Depends(get_current_user),
):
    result = kits_service.calculate_feasibility(
        template_id=body.template_id,
        beneficiary_group=body.beneficiary_group,
        size=body.size,
    )
    return KitCalculateResponse(**result)
