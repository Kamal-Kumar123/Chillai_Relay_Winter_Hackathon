"""Authentication and authorization."""
from __future__ import annotations

from typing import Optional

from fastapi import Depends, Header

from app.core.config import settings
from app.core.errors import ForbiddenError, UnauthorizedError


VALID_ROLES = {"collection_centre", "ngo", "volunteer", "coordinator"}

DEV_USERS = {
    "dev-coordinator-1": {
        "user_id": "dev-coordinator-1",
        "role": "coordinator",
        "organisation_id": "org-coord-1",
        "display_name": "Dev Coordinator",
        "email": "coordinator@demo.local",
    },
    "dev-ngo-1": {
        "user_id": "dev-ngo-1",
        "role": "ngo",
        "organisation_id": "org-ngo-1",
        "display_name": "Dev NGO User",
        "email": "ngo@demo.local",
    },
    "dev-ngo-2": {
        "user_id": "dev-ngo-2",
        "role": "ngo",
        "organisation_id": "org-ngo-2",
        "display_name": "Dev NGO User 2",
        "email": "ngo2@demo.local",
    },
    "dev-donor-1": {
        "user_id": "dev-donor-1",
        "role": "collection_centre",
        "organisation_id": "org-centre-1",
        "display_name": "Dev Donor",
        "email": "donor@demo.local",
    },
    "dev-donor-2": {
        "user_id": "dev-donor-2",
        "role": "collection_centre",
        "organisation_id": "org-centre-2",
        "display_name": "Dev Donor 2",
        "email": "donor2@demo.local",
    },
    "dev-volunteer-1": {
        "user_id": "dev-volunteer-1",
        "role": "volunteer",
        "organisation_id": "org-vol-1",
        "display_name": "Dev Volunteer",
        "email": "volunteer@demo.local",
    },
    "dev-volunteer-2": {
        "user_id": "dev-volunteer-2",
        "role": "volunteer",
        "organisation_id": "org-vol-2",
        "display_name": "Dev Volunteer 2",
        "email": "volunteer2@demo.local",
    },
}


class CurrentUser:
    def __init__(self, user_id: str, role: str, organisation_id: str, display_name: str, email: str):
        self.user_id = user_id
        self.role = role
        self.organisation_id = organisation_id
        self.display_name = display_name
        self.email = email


def _user_from_bearer(authorization: Optional[str]) -> Optional[CurrentUser]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        return None

    from app.services.google_auth import decode_session_token

    payload = decode_session_token(token)
    return CurrentUser(
        user_id=payload["sub"],
        role=payload["role"],
        organisation_id=payload["organisation_id"],
        display_name=payload.get("display_name", ""),
        email=payload.get("email", ""),
    )


async def get_current_user(
    authorization: Optional[str] = Header(None),
    x_user_id: Optional[str] = Header(None),
) -> CurrentUser:
    # Prefer Google / JWT session
    bearer_user = _user_from_bearer(authorization)
    if bearer_user:
        return bearer_user

    # Dev/test fallback only (API tests use X-User-Id)
    if settings.DEV_AUTH_ENABLED and x_user_id:
        user_data = DEV_USERS.get(x_user_id)
        if not user_data:
            raise UnauthorizedError(f"Unknown dev user: {x_user_id}")
        return CurrentUser(**user_data)

    if settings.AUTH_PROVIDER == "development" and settings.DEV_AUTH_ENABLED:
        user_data = DEV_USERS["dev-coordinator-1"]
        return CurrentUser(**user_data)

    raise UnauthorizedError("Sign in with Google required.")


def require_role(*roles: str):
    async def checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in roles:
            raise ForbiddenError(
                f"Role '{user.role}' not allowed. Required: {', '.join(roles)}"
            )
        return user
    return checker
