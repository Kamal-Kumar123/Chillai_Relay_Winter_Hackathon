"""API-level smoke / pipeline checks via FastAPI TestClient."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    # Ensure test table prefix already set by conftest before app import
    from app.main import app
    with TestClient(app) as c:
        yield c


def _headers(user_id: str = "dev-coordinator-1"):
    return {"X-User-Id": user_id}


def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "healthy"
    assert body["app_name"] == "Chillai Relay"


def test_auth_me(client):
    r = client.get("/api/v1/auth/me", headers=_headers())
    assert r.status_code == 200
    assert r.json()["role"] == "coordinator"


def test_auth_me_unknown_user(client):
    r = client.get("/api/v1/auth/me", headers=_headers("not-a-user"))
    assert r.status_code == 401


def test_list_inventory(client):
    r = client.get("/api/v1/inventory", headers=_headers())
    assert r.status_code == 200
    assert "items" in r.json()


def test_list_requests(client):
    r = client.get("/api/v1/requests", headers=_headers())
    assert r.status_code == 200
    assert "items" in r.json()


def test_kit_templates(client):
    r = client.get("/api/v1/kits/templates", headers=_headers())
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 4


def test_weather_endpoint(client):
    r = client.get("/api/v1/weather/srinagar", headers=_headers())
    assert r.status_code == 200
    body = r.json()
    assert "risk_indicators" in body


def test_analytics_overview(client):
    r = client.get("/api/v1/analytics/overview", headers=_headers())
    assert r.status_code == 200
    body = r.json()
    assert "available_resources" in body


def test_create_inventory_via_api(client, unique_id):
    payload = {
        "organisation_id": "org-centre-1",
        "category": "blanket",
        "size": "one_size",
        "beneficiary_group": "any",
        "condition": "new",
        "total_accepted_quantity": 7,
    }
    r = client.post(
        "/api/v1/inventory",
        headers={**_headers("dev-donor-1"), "Content-Type": "application/json"},
        json=payload,
    )
    assert r.status_code in (200, 201), r.text
    body = r.json()
    assert body["available_quantity"] == 7
    assert body["category"] == "blanket"


def test_extract_needs_fallback_via_api(client):
    """Without Ollama, extraction should still return structured fallback."""
    r = client.post(
        "/api/v1/requests/extract",
        headers={**_headers("dev-ngo-1"), "Content-Type": "application/json"},
        json={"text": "Hamein 5 blankets aur 3 jackets chahiye"},
    )
    # May be 200 with fallback, or 503 if strict — accept successful extraction shape
    assert r.status_code in (200, 201), r.text
    body = r.json()
    assert "items" in body or "requested_items" in body or "status" in body


def test_volunteer_cannot_generate_allocation(client):
    r = client.post(
        "/api/v1/allocations/generate",
        headers={**_headers("dev-volunteer-1"), "Content-Type": "application/json"},
        json={"algorithm": "greedy"},
    )
    assert r.status_code == 403
