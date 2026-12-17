"""Relief request schemas."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import BeneficiaryGroup, ItemCategory, ItemSize, RequestStatus


class RequestedItem(BaseModel):
    category: ItemCategory
    quantity: int = Field(ge=1)
    beneficiary_group: BeneficiaryGroup = BeneficiaryGroup.ANY
    size: Optional[ItemSize] = None


class RequestedKit(BaseModel):
    template_id: str
    quantity: int = Field(ge=1)
    beneficiary_group: BeneficiaryGroup = BeneficiaryGroup.ANY
    size: Optional[ItemSize] = None


class ExtractionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    language_hint: Optional[str] = None


class ExtractedItem(BaseModel):
    category: Optional[str] = None
    quantity: Optional[int] = None
    beneficiary_group: Optional[str] = None
    size: Optional[str] = None


class ExtractionResponse(BaseModel):
    items: List[ExtractedItem]
    deadline_text: Optional[str] = None
    deadline_iso: Optional[str] = None
    destination: Optional[str] = None
    missing_fields: List[str] = []
    notes: Optional[str] = None
    status: str = "PENDING_CONFIRMATION"
    original_text: str = ""
    extraction_mode: str = "ai"  # ai | fallback
    provider: Optional[str] = None
    ai_error: Optional[str] = None


class ReliefRequestCreate(BaseModel):
    organisation_id: str
    original_text: Optional[str] = None
    requested_items: List[RequestedItem] = []
    requested_kits: List[RequestedKit] = []
    deadline: Optional[str] = None
    destination: Optional[str] = None
    notes: Optional[str] = None
    status: str = "pending_confirmation"
    beneficiary_group: BeneficiaryGroup = BeneficiaryGroup.ANY
    priority_factors: Optional[Dict[str, Any]] = None


class ReliefRequestUpdate(BaseModel):
    requested_items: Optional[List[RequestedItem]] = None
    requested_kits: Optional[List[RequestedKit]] = None
    deadline: Optional[str] = None
    destination: Optional[str] = None
    notes: Optional[str] = None
    beneficiary_group: Optional[BeneficiaryGroup] = None
    priority_factors: Optional[Dict[str, Any]] = None


class ReliefRequestResponse(BaseModel):
    request_id: str
    organisation_id: str
    original_text: Optional[str] = None
    requested_items: List[Dict[str, Any]] = []
    requested_kits: List[Dict[str, Any]] = []
    allocated_quantities: Dict[str, Any] = {}
    fulfilled_quantities: Dict[str, Any] = {}
    deadline: Optional[str] = None
    destination: Optional[str] = None
    notes: Optional[str] = None
    beneficiary_group: str = "any"
    priority_factors: Dict[str, Any] = {}
    priority_score: float = 0.0
    status: str
    version: int
    created_at: str
    updated_at: str

    @field_validator(
        "priority_factors",
        "allocated_quantities",
        "fulfilled_quantities",
        mode="before",
    )
    @classmethod
    def none_to_empty_dict(cls, v: Any) -> Any:
        return {} if v is None else v


class ReliefRequestListResponse(BaseModel):
    items: List[ReliefRequestResponse]
    count: int
