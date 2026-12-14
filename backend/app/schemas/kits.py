"""Kit template schemas."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class KitTemplateItem(BaseModel):
    category: str
    quantity: int = Field(ge=1)


class KitTemplate(BaseModel):
    template_id: str
    name: str
    items: List[KitTemplateItem]
    beneficiary_group: Optional[str] = None


class KitCalculateRequest(BaseModel):
    template_id: Optional[str] = None
    beneficiary_group: Optional[str] = None
    size: Optional[str] = None


class KitFeasibility(BaseModel):
    template_id: str
    template_name: str
    max_complete_kits: int
    limiting_item: Optional[str] = None
    items_available: Dict[str, int] = {}


class KitCalculateResponse(BaseModel):
    feasibility: List[KitFeasibility]
    total_kits_possible: int
