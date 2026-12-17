"""Assignment schemas."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.common import AssignmentStatus


class AssignmentResponse(BaseModel):
    assignment_id: str
    plan_id: str
    request_id: str
    source_organisation_id: str
    destination_organisation_id: str
    volunteer_id: Optional[str] = None
    items: List[Dict[str, Any]] = []
    status: str
    deadline: Optional[str] = None
    picked_up_at: Optional[str] = None
    delivered_at: Optional[str] = None
    confirmed_at: Optional[str] = None
    version: int
    created_at: str
    updated_at: str


class AssignmentListResponse(BaseModel):
    items: List[AssignmentResponse]
    count: int


class DisruptionReport(BaseModel):
    reason: str = Field(min_length=1, max_length=1000)
    location: Optional[str] = None


class AssignVolunteerRequest(BaseModel):
    volunteer_id: str = Field(min_length=1)


class VolunteerOption(BaseModel):
    user_id: str
    display_name: str
    email: Optional[str] = None


class VolunteerListResponse(BaseModel):
    items: List[VolunteerOption]
    count: int
