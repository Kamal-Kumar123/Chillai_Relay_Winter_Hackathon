"""Google ID token verification and app session JWT."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt

from app.core.config import settings
from app.core.errors import UnauthorizedError, ValidationError

ROLE_PROFILES: Dict[str, Dict[str, str]] = {
    "coordinator": {
        "role": "coordinator",
        "organisation_id": "org-coord-1",
        "label": "Relief Coordinator",
    },
    "ngo": {
        "role": "ngo",
        "organisation_id": "org-ngo-1",
        "label": "NGO Partner",
    },
    "collection_centre": {
        "role": "collection_centre",
        "organisation_id": "org-centre-1",
        "label": "Collection Centre",
    },
    "volunteer": {
        "role": "volunteer",
        "organisation_id": "org-vol-1",
        "label": "Volunteer",
    },
}

# Roles anyone may pick on signup (coordinator is gated)
OPEN_ROLES = {"ngo", "collection_centre", "volunteer"}


def verify_google_id_token(credential: str) -> Dict[str, Any]:
    if not settings.GOOGLE_CLIENT_ID:
        raise ValidationError(
            "GOOGLE_CLIENT_ID is not configured on the server. "
            "Add it to backend/.env from Google Cloud Console."
        )

    try:
        from google.oauth2 import id_token
        from google.auth.transport import requests as google_requests

        idinfo = id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID,
        )
    except Exception as e:
        raise UnauthorizedError(f"Invalid Google token: {e}") from e

    if idinfo.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
        raise UnauthorizedError("Invalid Google token issuer.")

    email = idinfo.get("email")
    if not email or not idinfo.get("email_verified", False):
        raise UnauthorizedError("Google account email is missing or not verified.")

    return {
        "google_sub": idinfo["sub"],
        "email": email,
        "display_name": idinfo.get("name") or email.split("@")[0],
        "picture": idinfo.get("picture"),
    }


def create_session_token(
    *,
    google_sub: str,
    email: str,
    display_name: str,
    role: str,
    organisation_id: str,
) -> str:
    if role not in ROLE_PROFILES:
        raise ValidationError(f"Invalid role: {role}")

    now = datetime.now(timezone.utc)
    payload = {
        "sub": f"google:{google_sub}",
        "email": email,
        "display_name": display_name,
        "role": role,
        "organisation_id": organisation_id,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=settings.JWT_EXPIRE_HOURS)).timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_session_token(token: str) -> Dict[str, Any]:
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError as e:
        raise UnauthorizedError("Session expired. Please sign in again.") from e
    except jwt.InvalidTokenError as e:
        raise UnauthorizedError("Invalid session token.") from e


def build_user_from_google(google_profile: Dict[str, Any], role: str) -> Dict[str, Any]:
    profile = ROLE_PROFILES.get(role)
    if not profile:
        raise ValidationError(f"Invalid role: {role}. Choose one of: {', '.join(ROLE_PROFILES)}")

    return {
        "user_id": f"google:{google_profile['google_sub']}",
        "role": profile["role"],
        "organisation_id": profile["organisation_id"],
        "display_name": google_profile["display_name"],
        "email": google_profile["email"],
        "picture": google_profile.get("picture"),
    }
