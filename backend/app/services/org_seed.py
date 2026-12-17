"""Seed default Kashmir collection centres / orgs if missing."""
from __future__ import annotations

from typing import Any, Dict, List

from app.core.logging import logger
from app.repositories import organisations as org_repo

# Demo centres — location-wise stock hubs
DEFAULT_ORGS: List[Dict[str, Any]] = [
    {
        "organisation_id": "org-centre-srinagar",
        "name": "Srinagar Collection Hub",
        "type": "collection_centre",
        "location_name": "Srinagar, Lal Chowk",
        "latitude": 34.0837,
        "longitude": 74.7973,
        "verified": True,
    },
    {
        "organisation_id": "org-centre-sonamarg",
        "name": "Sonamarg Relief Collection Point",
        "type": "collection_centre",
        "location_name": "Sonamarg, Baltal Road",
        "latitude": 34.3000,
        "longitude": 75.3000,
        "verified": True,
    },
    {
        "organisation_id": "org-centre-anantnag",
        "name": "Anantnag Winter Stock Centre",
        "type": "collection_centre",
        "location_name": "Anantnag, Khanabal",
        "latitude": 33.7311,
        "longitude": 75.1487,
        "verified": True,
    },
    {
        "organisation_id": "org-centre-baramulla",
        "name": "Baramulla Collection Centre",
        "type": "collection_centre",
        "location_name": "Baramulla, Town Centre",
        "latitude": 34.1986,
        "longitude": 74.3639,
        "verified": True,
    },
    {
        "organisation_id": "org-centre-1",
        "name": "Default Collection Centre",
        "type": "collection_centre",
        "location_name": "Srinagar (default)",
        "latitude": 34.0837,
        "longitude": 74.7973,
        "verified": True,
    },
    {
        "organisation_id": "org-ngo-1",
        "name": "Kashmir Relief NGO",
        "type": "ngo",
        "location_name": "Srinagar",
        "latitude": 34.0837,
        "longitude": 74.7973,
        "verified": True,
    },
    {
        "organisation_id": "org-coord-1",
        "name": "Relief Coordination Cell",
        "type": "coordinator",
        "location_name": "Srinagar",
        "latitude": 34.0837,
        "longitude": 74.7973,
        "verified": True,
    },
    {
        "organisation_id": "org-vol-1",
        "name": "Volunteer Network",
        "type": "volunteer",
        "location_name": "Kashmir Valley",
        "latitude": 34.0837,
        "longitude": 74.7973,
        "verified": True,
    },
]


def ensure_default_organisations() -> int:
    created = 0
    existing_ids = {o.get("organisation_id") for o in org_repo.list_organisations()}
    for org in DEFAULT_ORGS:
        if org["organisation_id"] in existing_ids:
            continue
        org_repo.create_organisation(org)
        created += 1
    if created:
        logger.info(f"Seeded {created} organisations")
    return created
