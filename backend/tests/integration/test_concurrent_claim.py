"""Feature test: concurrent volunteer claims — exactly one winner."""
from __future__ import annotations

import threading

from app.core.errors import AssignmentAlreadyClaimedError
from app.repositories import assignments as asgn_repo


def test_only_one_volunteer_wins_concurrent_claim(unique_id):
    assignment = asgn_repo.create_assignment({
        "plan_id": f"plan-conc-{unique_id}",
        "request_id": f"req-conc-{unique_id}",
        "source_organisation_id": f"org-centre-{unique_id}",
        "destination_organisation_id": f"org-ngo-{unique_id}",
        "items": [{"inventory_id": f"inv-{unique_id}", "category": "blanket", "quantity": 2}],
    })
    asgn_id = assignment["assignment_id"]

    results = {}
    errors = {}
    barrier = threading.Barrier(2)

    def claim(vol_id: str):
        try:
            barrier.wait(timeout=5)
            results[vol_id] = asgn_repo.claim_assignment(asgn_id, vol_id)
        except AssignmentAlreadyClaimedError as e:
            errors[vol_id] = e
        except Exception as e:
            errors[vol_id] = e

    t1 = threading.Thread(target=claim, args=("vol-a",))
    t2 = threading.Thread(target=claim, args=("vol-b",))
    t1.start()
    t2.start()
    t1.join(timeout=10)
    t2.join(timeout=10)

    assert len(results) == 1, f"Expected 1 success, got {results.keys()} errors={errors}"
    assert len(errors) == 1

    final = asgn_repo.get_assignment(asgn_id)
    assert final["status"] == "claimed"
    assert final["volunteer_id"] in ("vol-a", "vol-b")
