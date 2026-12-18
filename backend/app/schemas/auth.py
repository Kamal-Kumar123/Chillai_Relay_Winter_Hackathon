"""Auth schemas."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class DevLoginRequest(BaseModel):
    user_id: str


class GoogleLoginRequest(BaseModel):
    credential: str = Field(min_length=10, description="Google ID token from GIS")
    role: str = Field(description="App role after Google sign-in")


class UserResponse(BaseModel):
    user_id: str
    role: str
    organisation_id: str
    display_name: str
    email: str
    picture: Optional[str] = None
    access_token: Optional[str] = None
    token_type: Optional[str] = "Bearer"
    coordinator_request_status: Optional[str] = None


class OrganisationResponse(BaseModel):
    organisation_id: str
    name: str
    type: str
    latitude: float = 0.0
    longitude: float = 0.0
    location_name: str = ""
    verified: bool = False
    created_at: str = ""
    hub_organisation_id: Optional[str] = None


class OrganisationListResponse(BaseModel):
    items: List[OrganisationResponse]
    count: int
