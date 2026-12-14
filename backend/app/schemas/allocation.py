"""Allocation schemas."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import PlanStatus


class AllocationItem(BaseModel):
    inventory_id: str
    request_id: str
    category: str
    quantity: int = Field(ge=0)
    size: Optional[str] = None
    beneficiary_group: Optional[str] = None


class ShortageItem(BaseModel):
    request_id: str
    category: str
    needed: int
    allocated: int
    deficit: int


class GenerateAllocationRequest(BaseModel):
    request_ids: Optional[List[str]] = None
    algorithm: str = "cp_sat"


class AllocationPlanResponse(BaseModel):
    plan_id: str
    algorithm: str
    solver_status: str
    allocations: List[Dict[str, Any]]
    shortages: List[Dict[str, Any]]
    objective_metrics: Dict[str, Any] = {}
    explanation: Optional[str] = None
    status: str
    version: int
    approved_by: Optional[str] = None
    created_at: str
    updated_at: str
    input_snapshot: Optional[Dict[str, Any]] = None


class AllocationPlanListResponse(BaseModel):
    items: List[AllocationPlanResponse]
    count: int


class ExplainRequest(BaseModel):
    plan_id: str
