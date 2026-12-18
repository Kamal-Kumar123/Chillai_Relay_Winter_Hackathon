"""Auth routes."""
from __future__ import annotations

from typing import Dict, List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.config import settings
from app.core.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.core.security import CurrentUser, DEV_USERS, get_current_user, require_role
from app.schemas.auth import (
    DevLoginRequest,
    GoogleLoginRequest,
    OrganisationListResponse,
    OrganisationResponse,
    UserResponse,
)
from app.repositories import organisations as org_repo
from app.repositories import users as users_repo
from app.services import google_auth as google_auth_service
from app.services.google_auth import OPEN_ROLES, ROLE_PROFILES

router = APIRouter(prefix="/auth", tags=["auth"])

# Shared seed orgs — must not be reused for every new Google signup
_SHARED_ROLE_ORGS = {
    "ngo": "org-ngo-1",
    "collection_centre": "org-centre-1",
}


class CoordinatorRequestItem(BaseModel):
    user_id: str
    email: str
    display_name: str
    role: str
    coordinator_request_status: str
    coordinator_request_at: Optional[str] = None


class CoordinatorRequestListResponse(BaseModel):
    items: List[CoordinatorRequestItem]
    count: int


def _is_bootstrap_coordinator(email: str) -> bool:
    return email.strip().lower() in settings.get_coordinator_bootstrap_emails()


def _ensure_personal_organisation(
    *,
    role: str,
    google_sub: str,
    display_name: str,
    email: str,
) -> str:
    """One organisation per NGO / collection-centre Google account."""
    org_id = f"org-{role.replace('_', '-')}-{google_sub[:12]}"
    try:
        org_repo.get_organisation(org_id)
    except NotFoundError:
        label = ROLE_PROFILES.get(role, {}).get("label", role)
        org_repo.create_organisation(
            {
                "organisation_id": org_id,
                "name": f"{display_name} ({label})",
                "type": role,
                "location_name": "",
                "verified": False,
                "created_by_email": email,
            }
        )
    return org_id


def _resolve_organisation_id(
    *,
    role: str,
    google_sub: str,
    display_name: str,
    email: str,
    existing: Optional[Dict],
) -> str:
    """Keep stable tenant id; never put every NGO on org-ngo-1."""
    if role == "coordinator":
        return "org-coord-1"
    if role == "volunteer":
        return "org-vol-1"  # shared claim pool is intentional

    prior = (existing or {}).get("organisation_id") or ""
    shared = _SHARED_ROLE_ORGS.get(role)
    if prior and prior != shared:
        return prior

    return _ensure_personal_organisation(
        role=role,
        google_sub=google_sub,
        display_name=display_name,
        email=email,
    )


def _resolve_login_role(
    *,
    email: str,
    user_id: str,
    requested_role: str,
    existing: Optional[Dict],
) -> str:
    """Coordinator only via bootstrap or prior approval; otherwise open roles only."""
    if existing and existing.get("role") == "coordinator":
        return "coordinator"
    if existing and existing.get("coordinator_request_status") == "approved":
        return "coordinator"
    if _is_bootstrap_coordinator(email):
        return "coordinator"

    if requested_role == "coordinator":
        raise ForbiddenError(
            "Coordinator role cannot be self-assigned. "
            "Sign in with an open role, then request access from Settings."
        )

    if requested_role not in OPEN_ROLES:
        raise ValidationError(
            f"Invalid role: {requested_role}. Choose one of: {', '.join(sorted(OPEN_ROLES))}"
        )
    return requested_role


class UpdateProfileRequest(BaseModel):
    display_name: Optional[str] = None


@router.get("/me", response_model=UserResponse)
async def get_me(user: CurrentUser = Depends(get_current_user)):
    stored = users_repo.get_user(user.user_id)
    return UserResponse(
        user_id=user.user_id,
        role=user.role,
        organisation_id=user.organisation_id,
        display_name=(stored.get("display_name") if stored else None) or user.display_name,
        email=user.email,
        coordinator_request_status=(
            stored.get("coordinator_request_status", "none") if stored else "none"
        ),
    )


@router.patch("/me", response_model=UserResponse)
async def update_me(
    body: UpdateProfileRequest,
    user: CurrentUser = Depends(get_current_user),
):
    """Update profile fields (display name). Role changes go through coordinator approval."""
    name = (body.display_name or "").strip()
    if not name or len(name) < 2:
        raise ValidationError("Display name must be at least 2 characters.")
    if len(name) > 80:
        raise ValidationError("Display name must be at most 80 characters.")

    stored = users_repo.get_user(user.user_id) or {
        "user_id": user.user_id,
        "role": user.role,
        "organisation_id": user.organisation_id,
        "email": user.email,
    }
    stored["display_name"] = name
    stored["email"] = stored.get("email") or user.email
    stored["role"] = stored.get("role") or user.role
    stored["organisation_id"] = stored.get("organisation_id") or user.organisation_id
    saved = users_repo.upsert_user(stored)

    return UserResponse(
        user_id=user.user_id,
        role=user.role,
        organisation_id=user.organisation_id,
        display_name=saved.get("display_name") or name,
        email=user.email,
        coordinator_request_status=saved.get("coordinator_request_status", "none"),
    )


@router.get("/config")
async def auth_config():
    return {
        "auth_provider": settings.AUTH_PROVIDER,
        "google_enabled": bool(settings.GOOGLE_CLIENT_ID),
        "google_client_id": settings.GOOGLE_CLIENT_ID or None,
        "dev_auth_enabled": settings.DEV_AUTH_ENABLED,
        "open_roles": sorted(OPEN_ROLES),
    }


@router.post("/google", response_model=UserResponse)
async def google_login(body: GoogleLoginRequest):
    """Verify Google ID token, bind selected app role, return session JWT."""
    google_profile = google_auth_service.verify_google_id_token(body.credential)
    user_id = f"google:{google_profile['google_sub']}"
    existing = users_repo.get_user(user_id)

    role = _resolve_login_role(
        email=google_profile["email"],
        user_id=user_id,
        requested_role=body.role,
        existing=existing,
    )
    organisation_id = _resolve_organisation_id(
        role=role,
        google_sub=google_profile["google_sub"],
        display_name=google_profile["display_name"],
        email=google_profile["email"],
        existing=existing,
    )
    user = google_auth_service.build_user_from_google(google_profile, role)
    user["organisation_id"] = organisation_id

    request_status = (existing or {}).get("coordinator_request_status", "none")
    if role == "coordinator":
        request_status = "approved"

    users_repo.upsert_user(
        {
            "user_id": user["user_id"],
            "email": user["email"],
            "display_name": user["display_name"],
            "picture": user.get("picture"),
            "role": user["role"],
            "organisation_id": organisation_id,
            "coordinator_request_status": request_status,
        }
    )

    token = google_auth_service.create_session_token(
        google_sub=google_profile["google_sub"],
        email=user["email"],
        display_name=user["display_name"],
        role=user["role"],
        organisation_id=organisation_id,
    )
    return UserResponse(
        **user,
        access_token=token,
        token_type="Bearer",
        coordinator_request_status=request_status,
    )


@router.post("/dev-login", response_model=UserResponse)
async def dev_login(body: DevLoginRequest):
    if not settings.DEV_AUTH_ENABLED:
        raise ForbiddenError("Dev login disabled in this environment.")
    user_data = DEV_USERS.get(body.user_id)
    if not user_data:
        raise ForbiddenError(f"Unknown dev user: {body.user_id}")
    return UserResponse(**user_data)


@router.post("/coordinator-request")
async def request_coordinator_access(user: CurrentUser = Depends(get_current_user)):
    if user.role == "coordinator":
        raise ConflictError("ALREADY_COORDINATOR", "You already have coordinator access.")

    stored = users_repo.get_user(user.user_id)
    if not stored:
        # Persist shell record if somehow missing
        stored = users_repo.upsert_user(
            {
                "user_id": user.user_id,
                "email": user.email,
                "display_name": user.display_name,
                "role": user.role,
                "organisation_id": user.organisation_id,
                "coordinator_request_status": "none",
            }
        )

    status = stored.get("coordinator_request_status", "none")
    if status == "pending":
        raise ConflictError("REQUEST_PENDING", "Coordinator access request is already pending.")
    if status == "approved":
        raise ConflictError(
            "ALREADY_APPROVED",
            "Coordinator access was already approved. Sign out and sign in again.",
        )

    updated = users_repo.set_coordinator_request(user.user_id, "pending")
    return {
        "ok": True,
        "coordinator_request_status": updated["coordinator_request_status"],
        "message": "Request sent. An existing coordinator must approve it.",
    }


@router.get("/coordinator-requests", response_model=CoordinatorRequestListResponse)
async def list_coordinator_requests(
    user: CurrentUser = Depends(require_role("coordinator")),
):
    items = users_repo.list_pending_coordinator_requests()
    return CoordinatorRequestListResponse(
        items=[
            CoordinatorRequestItem(
                user_id=i["user_id"],
                email=i.get("email", ""),
                display_name=i.get("display_name", ""),
                role=i.get("role", ""),
                coordinator_request_status=i.get("coordinator_request_status", "pending"),
                coordinator_request_at=i.get("coordinator_request_at"),
            )
            for i in items
        ],
        count=len(items),
    )


@router.post("/coordinator-requests/{user_id}/approve")
async def approve_coordinator_request(
    user_id: str,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    if user_id == user.user_id:
        raise ValidationError("Cannot approve your own request.")
    stored = users_repo.get_user(user_id)
    if not stored:
        raise ForbiddenError("User not found.")
    if stored.get("coordinator_request_status") != "pending":
        raise ConflictError("NOT_PENDING", "No pending coordinator request for this user.")
    updated = users_repo.promote_to_coordinator(user_id)
    return {
        "ok": True,
        "user_id": updated["user_id"],
        "role": updated["role"],
        "coordinator_request_status": updated["coordinator_request_status"],
        "message": "User promoted to coordinator. They must sign in again.",
    }


@router.post("/coordinator-requests/{user_id}/reject")
async def reject_coordinator_request(
    user_id: str,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    stored = users_repo.get_user(user_id)
    if not stored:
        raise ForbiddenError("User not found.")
    if stored.get("coordinator_request_status") != "pending":
        raise ConflictError("NOT_PENDING", "No pending coordinator request for this user.")
    updated = users_repo.reject_coordinator_request(user_id)
    return {
        "ok": True,
        "user_id": updated["user_id"],
        "coordinator_request_status": updated["coordinator_request_status"],
        "message": "Coordinator request rejected.",
    }


@router.get("/organisations", response_model=OrganisationListResponse, tags=["organisations"])
async def list_organisations(user: CurrentUser = Depends(get_current_user)):
    orgs = org_repo.list_organisations()
    # Collection centres only see their own org record (no peer centre directory)
    if user.role == "collection_centre":
        orgs = [o for o in orgs if o.get("organisation_id") == user.organisation_id]
    items = [OrganisationResponse(**o) for o in orgs]
    return OrganisationListResponse(items=items, count=len(items))
