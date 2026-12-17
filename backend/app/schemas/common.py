"""Common schema types."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ItemCategory(str, Enum):
    BLANKET = "blanket"
    JACKET = "jacket"
    SOCKS = "socks"
    WINTER_SHOES = "winter_shoes"
    SWEATER = "sweater"
    GLOVES = "gloves"
    WINTER_CAP = "winter_cap"


class ItemSize(str, Enum):
    XS = "xs"
    S = "s"
    M = "m"
    L = "l"
    XL = "xl"
    XXL = "xxl"
    ONE_SIZE = "one_size"
    CHILD_S = "child_s"
    CHILD_M = "child_m"
    CHILD_L = "child_l"


class BeneficiaryGroup(str, Enum):
    ADULT = "adult"
    CHILD = "child"
    ELDERLY = "elderly"
    ANY = "any"


class ItemCondition(str, Enum):
    NEW = "new"
    GOOD = "good"
    FAIR = "fair"
    DAMAGED = "damaged"


class UserRole(str, Enum):
    COLLECTION_CENTRE = "collection_centre"
    NGO = "ngo"
    VOLUNTEER = "volunteer"
    COORDINATOR = "coordinator"


class RequestStatus(str, Enum):
    DRAFT = "draft"
    PENDING_CONFIRMATION = "pending_confirmation"
    CONFIRMED = "confirmed"
    PARTIALLY_ALLOCATED = "partially_allocated"
    FULLY_ALLOCATED = "fully_allocated"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


class PlanStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class AssignmentStatus(str, Enum):
    OPEN = "open"
    CLAIMED = "claimed"
    PICKED_UP = "picked_up"
    DELIVERED = "delivered"
    RECEIPT_CONFIRMED = "receipt_confirmed"
    CANCELLED = "cancelled"
    DISRUPTED = "disrupted"


class ReplanningStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class NotificationType(str, Enum):
    ALLOCATION_APPROVED = "allocation_approved"
    ASSIGNMENT_AVAILABLE = "assignment_available"
    ASSIGNMENT_CLAIMED = "assignment_claimed"
    DELIVERY_STATUS_CHANGED = "delivery_status_changed"
    WEATHER_RISK_DETECTED = "weather_risk_detected"
    REPLANNING_APPROVED = "replanning_approved"
    ASSIGNMENT_CANCELLED = "assignment_cancelled"


class ErrorResponse(BaseModel):
    error: Dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    environment: str
    version: str = "0.1.0"
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    weather_provider: Optional[str] = None
    allow_cloud_llm: Optional[bool] = None
    auth_provider: Optional[str] = None


class DependencyHealth(BaseModel):
    name: str
    status: str
    latency_ms: Optional[float] = None
    message: Optional[str] = None


class HealthDependenciesResponse(BaseModel):
    status: str
    dependencies: List[DependencyHealth]
