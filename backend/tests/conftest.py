"""Test configuration and shared fixtures."""
from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

import pytest

# Force test environment BEFORE any app imports
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

os.environ["APP_ENV"] = "development"
os.environ["DYNAMODB_ENDPOINT_URL"] = "http://127.0.0.1:8001"
os.environ["DYNAMODB_TABLE_PREFIX"] = "chillai-test"
os.environ["AWS_ACCESS_KEY_ID"] = "local"
os.environ["AWS_SECRET_ACCESS_KEY"] = "local"
os.environ["AWS_REGION"] = "ap-south-1"
os.environ["ALLOW_CLOUD_LLM"] = "false"
os.environ["LLM_PROVIDER"] = "ollama"
os.environ["LLM_TIMEOUT_SECONDS"] = "3"  # fail fast when Ollama is down
os.environ["WEATHER_PROVIDER"] = "fixture"
os.environ["DEV_AUTH_ENABLED"] = "true"
os.environ["AUTH_PROVIDER"] = "development"


@pytest.fixture(scope="session", autouse=True)
def ensure_test_tables():
    """Create DynamoDB Local tables with chillai-test prefix once per session."""
    from app.core.config import settings
    import app.repositories.dynamodb as ddb

    # Mutate in-place so all `from app.core.config import settings` refs stay valid
    settings.DYNAMODB_TABLE_PREFIX = "chillai-test"
    settings.DYNAMODB_ENDPOINT_URL = "http://127.0.0.1:8001"
    settings.LLM_TIMEOUT_SECONDS = 3
    settings.WEATHER_PROVIDER = "fixture"

    ddb._client = None
    ddb._resource = None

    try:
        ddb.create_tables()
    except Exception as e:
        pytest.skip(f"DynamoDB Local unavailable: {e}")
    yield


@pytest.fixture
def unique_id():
    return uuid.uuid4().hex[:8]


@pytest.fixture
def sample_inventory(unique_id):
    """Create a fresh inventory item for isolated tests."""
    from app.repositories import inventory as inv_repo

    item = inv_repo.create_inventory({
        "organisation_id": f"org-test-{unique_id}",
        "category": "blanket",
        "size": "one_size",
        "beneficiary_group": "any",
        "condition": "new",
        "total_accepted_quantity": 20,
    })
    return item


@pytest.fixture
def sample_jacket_inventory(unique_id):
    from app.repositories import inventory as inv_repo

    return inv_repo.create_inventory({
        "organisation_id": f"org-test-{unique_id}",
        "category": "jacket",
        "size": "m",
        "beneficiary_group": "adult",
        "condition": "new",
        "total_accepted_quantity": 10,
    })


@pytest.fixture
def sample_socks_inventory(unique_id):
    from app.repositories import inventory as inv_repo

    return inv_repo.create_inventory({
        "organisation_id": f"org-test-{unique_id}",
        "category": "socks",
        "size": "one_size",
        "beneficiary_group": "any",
        "condition": "new",
        "total_accepted_quantity": 15,
    })


@pytest.fixture
def confirmed_request(unique_id):
    from app.repositories import requests as req_repo

    return req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": "Need 5 blankets urgently",
        "requested_items": [
            {"category": "blanket", "quantity": 5, "beneficiary_group": "any", "size": None},
        ],
        "beneficiary_group": "any",
        "status": "confirmed",
    })


@pytest.fixture
def kit_request(unique_id):
    """Request needing blanket + jacket + socks (adult kit)."""
    from app.repositories import requests as req_repo

    return req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": "Need adult winter kits for 3 people",
        "requested_items": [
            {"category": "blanket", "quantity": 3, "beneficiary_group": "adult", "size": None},
            {"category": "jacket", "quantity": 3, "beneficiary_group": "adult", "size": "m"},
            {"category": "socks", "quantity": 3, "beneficiary_group": "adult", "size": None},
        ],
        "beneficiary_group": "adult",
        "status": "confirmed",
    })
