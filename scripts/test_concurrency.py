"""Test concurrent operations against DynamoDB Local."""
import sys
import time
import threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.repositories.dynamodb import create_tables
from app.repositories import assignments as asgn_repo
from app.core.errors import AssignmentAlreadyClaimedError


def test_concurrent_claims():
    """Two volunteers claim the same assignment simultaneously."""
    print("=== Test: Concurrent Assignment Claims ===")
    create_tables()

    assignment = asgn_repo.create_assignment({
        "plan_id": "test-plan-1",
        "request_id": "test-req-1",
        "source_organisation_id": "org-centre-1",
        "destination_organisation_id": "org-ngo-1",
        "items": [{"category": "blanket", "quantity": 5}],
    })
    asgn_id = assignment["assignment_id"]
    print(f"Created assignment: {asgn_id}")

    results = {"vol-1": None, "vol-2": None}
    errors = {"vol-1": None, "vol-2": None}

    def claim(vol_id):
        try:
            result = asgn_repo.claim_assignment(asgn_id, vol_id)
            results[vol_id] = result
        except AssignmentAlreadyClaimedError as e:
            errors[vol_id] = str(e)
        except Exception as e:
            errors[vol_id] = str(e)

    t1 = threading.Thread(target=claim, args=("vol-1",))
    t2 = threading.Thread(target=claim, args=("vol-2",))

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    success = sum(1 for r in results.values() if r is not None)
    failures = sum(1 for e in errors.values() if e is not None)

    print(f"  Successes: {success}")
    print(f"  Failures: {failures}")

    if success == 1 and failures == 1:
        winner = "vol-1" if results["vol-1"] else "vol-2"
        print(f"  ✓ PASS - Exactly one claim succeeded (winner: {winner})")
    else:
        print(f"  ✗ FAIL - Expected 1 success and 1 failure")

    final = asgn_repo.get_assignment(asgn_id)
    print(f"  Final status: {final['status']}, volunteer: {final.get('volunteer_id')}")


if __name__ == "__main__":
    test_concurrency_claims = test_concurrent_claims
    test_concurrency_claims()
