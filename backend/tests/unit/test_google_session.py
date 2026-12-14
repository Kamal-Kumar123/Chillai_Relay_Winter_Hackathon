"""Unit tests for Google session JWT (no live Google call)."""
import pytest
from app.services.google_auth import (
    ROLE_PROFILES,
    build_user_from_google,
    create_session_token,
    decode_session_token,
)
from app.core.errors import ValidationError, UnauthorizedError


def test_build_user_from_google_roles():
    profile = {
        "google_sub": "abc123",
        "email": "user@gmail.com",
        "display_name": "Test User",
    }
    user = build_user_from_google(profile, "volunteer")
    assert user["user_id"] == "google:abc123"
    assert user["role"] == "volunteer"
    assert user["organisation_id"] == ROLE_PROFILES["volunteer"]["organisation_id"]


def test_session_token_roundtrip():
    token = create_session_token(
        google_sub="sub999",
        email="a@gmail.com",
        display_name="A",
        role="coordinator",
        organisation_id="org-coord-1",
    )
    payload = decode_session_token(token)
    assert payload["sub"] == "google:sub999"
    assert payload["role"] == "coordinator"
    assert payload["email"] == "a@gmail.com"


def test_invalid_role_rejected():
    with pytest.raises(ValidationError):
        build_user_from_google(
            {"google_sub": "x", "email": "e@g.com", "display_name": "E"},
            "hacker",
        )


def test_invalid_token_rejected():
    with pytest.raises(UnauthorizedError):
        decode_session_token("not.a.valid.jwt")
