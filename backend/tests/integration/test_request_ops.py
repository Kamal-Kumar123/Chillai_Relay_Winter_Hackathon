"""Feature tests: relief request create / confirm / cancel."""
from app.repositories import requests as req_repo


def test_create_draft_request(unique_id):
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": "Need jackets",
        "requested_items": [
            {"category": "jacket", "quantity": 4, "beneficiary_group": "child", "size": "child_m"},
        ],
        "beneficiary_group": "child",
        "status": "draft",
    })
    assert req["status"] == "draft"
    assert req["request_id"].startswith("req-")
    assert len(req["requested_items"]) == 1


def test_confirm_request(unique_id):
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": "Need 2 blankets",
        "requested_items": [
            {"category": "blanket", "quantity": 2, "beneficiary_group": "any"},
        ],
        "status": "draft",
    })
    updated = req_repo.update_request_status(req["request_id"], "confirmed", req["version"])
    assert updated["status"] == "confirmed"
    assert updated["version"] == 2


def test_list_by_status(confirmed_request):
    items = req_repo.list_requests(status="confirmed")
    ids = {r["request_id"] for r in items}
    assert confirmed_request["request_id"] in ids


def test_cancel_request(unique_id):
    req = req_repo.create_request({
        "organisation_id": f"org-ngo-{unique_id}",
        "original_text": "Cancel me",
        "requested_items": [{"category": "socks", "quantity": 1, "beneficiary_group": "any"}],
        "status": "confirmed",
    })
    cancelled = req_repo.update_request_status(req["request_id"], "cancelled", req["version"])
    assert cancelled["status"] == "cancelled"
