"""Replanning approve must cancel assignments AND release reserved inventory."""
from __future__ import annotations

from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import weather as weather_repo
from app.repositories import replanning as replan_repo
from app.services import allocation as alloc_service
from app.services import reservation as res_service
from app.services import replanning as replan_service
from app.services.weather import calculate_risk


def test_approve_replanning_releases_reserved_inventory(unique_id, monkeypatch):
    inv = inv_repo.create_inventory({
        "organisation_id": f"org-centre-rp-{unique_id}",
        "category": "blanket",
        "size": "one_size",
        "beneficiary_group": "any",
        "condition": "new",
        "total_accepted_quantity": 10,
    })
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-rp-{unique_id}",
        "original_text": "Need 4 blankets",
        "requested_items": [
            {"category": "blanket", "quantity": 4, "beneficiary_group": "any", "size": None},
        ],
        "beneficiary_group": "any",
        "status": "confirmed",
    })

    monkeypatch.setattr(
        "app.services.allocation.inv_repo.get_available_inventory",
        lambda: [inv_repo.get_inventory(inv["inventory_id"])],
    )

    plan = alloc_service.generate_allocation(
        request_ids=[req["request_id"]],
        algorithm="greedy",
        actor_id="coord",
    )
    approval = res_service.approve_allocation(plan["plan_id"], "coord")
    assert approval["assignments_created"] >= 1

    after_approve = inv_repo.get_inventory(inv["inventory_id"])
    assert after_approve["reserved_quantity"] == 4
    assert after_approve["available_quantity"] == 6

    # Seed high-risk weather so generate_replanning_proposal can find work
    forecast = [
        {"snowfall": 5.0, "temperature_2m": -12.0, "wind_speed_10m": 40.0}
        for _ in range(24)
    ]
    weather_repo.save_snapshot({
        "location_id": f"test-loc-{unique_id}",
        "latitude": 34.0,
        "longitude": 74.0,
        "forecast": forecast,
        "source": "fixture",
        "mode": "fixture",
        "risk_indicators": calculate_risk(forecast),
        "fetched_at": "2026-12-13T00:00:00+00:00",
        "expires_at": "2099-01-01T00:00:00+00:00",
    })

    proposal = replan_service.generate_replanning_proposal()
    assert proposal.get("proposal_id") or proposal.get("status") != "no_action"
    if proposal.get("status") == "no_action":
        # Force a proposal against our assignment if generate filtered differently
        asgn_id = approval["assignment_ids"][0]
        proposal = replan_repo.create_proposal({
            "affected_plan_ids": [plan["plan_id"]],
            "affected_assignment_ids": [asgn_id],
            "original_versions": {asgn_id: 1},
            "previous_plan": {},
            "proposed_plan": {"action": "cancel_and_release"},
            "weather_snapshot_id": f"test-loc-{unique_id}",
            "reason": "Forced test proposal",
        })

    result = replan_service.approve_proposal(proposal["proposal_id"], "coord")
    assert result.get("inventory_released") is True
    assert approval["assignment_ids"][0] in result.get("cancelled_assignments", [])

    after_replan = inv_repo.get_inventory(inv["inventory_id"])
    assert after_replan["reserved_quantity"] == 0
    assert after_replan["available_quantity"] == 10
