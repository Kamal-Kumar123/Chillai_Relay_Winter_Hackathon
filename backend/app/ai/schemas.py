"""AI response schemas for structured extraction."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ExtractedItemSchema(BaseModel):
    category: Optional[str] = Field(None, description="Item category: blanket, jacket, socks, winter_shoes, sweater, gloves, winter_cap")
    quantity: Optional[int] = Field(None, description="Number of items needed", ge=0)
    beneficiary_group: Optional[str] = Field(None, description="Beneficiary: adult, child, elderly, any")
    size: Optional[str] = Field(None, description="Size: xs, s, m, l, xl, xxl, child_s, child_m, child_l, one_size")


class ExtractionResultSchema(BaseModel):
    items: List[ExtractedItemSchema] = Field(default_factory=list)
    deadline_text: Optional[str] = Field(None, description="Deadline as mentioned in original text")
    deadline_iso: Optional[str] = Field(None, description="Deadline in ISO format if determinable")
    destination: Optional[str] = Field(None, description="Delivery destination if mentioned")
    missing_fields: List[str] = Field(default_factory=list, description="Fields that could not be determined")
    notes: Optional[str] = Field(None, description="Additional relevant information")


class ExplanationSchema(BaseModel):
    summary: str = Field("", description="Brief summary of the allocation")
    priority_reasoning: str = Field("", description="Why shelters were prioritized this way")
    shortage_explanation: str = Field("", description="What couldn't be allocated and why")
    weather_impact: str = Field("", description="How weather affected the plan")
    recommendations: List[str] = Field(default_factory=list, description="Suggested actions")
