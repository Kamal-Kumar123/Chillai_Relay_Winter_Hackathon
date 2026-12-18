"""Create one open volunteer assignment for demo (claim → pickup → deliver)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo
from app.repositories import assignments as asgn_repo

DEST = "org-ngo-1"
QTY = 5


def main() -> None:
    inv_list = inv_repo.list_inventory()
    candidates = [
        i
        for i in inv_list
        if int(i.get("available_quantity") or 0) >= QTY
        and (i.get("condition") or "") != "damaged"
    ]
    if not candidates:
        print("FAIL: no inventory with available_quantity >=", QTY)
        print("Add donations as Collection Centre first, then re-run.")
        sys.exit(1)

    inv = candidates[0]
    inv_id = inv["inventory_id"]
    src = inv["organisation_id"]
    cat = inv.get("category") or "blanket"

    # Reserve stock so pickup can move reserved → dispatched
    updated = inv_repo.update_inventory(
        inv_id,
        {
            "available_quantity": int(inv["available_quantity"]) - QTY,
            "reserved_quantity": int(inv.get("reserved_quantity") or 0) + QTY,
        },
        int(inv["version"]),
    )

    req = req_repo.create_request(
        {
            "organisation_id": DEST,
            "status": "confirmed",
            "requested_items": [
                {
                    "category": cat,
                    "quantity": QTY,
                    "size": inv.get("size") or "one_size",
                    "beneficiary_group": inv.get("beneficiary_group") or "any",
                }
            ],
            "allocated_quantities": {cat: QTY},
            "fulfilled_quantities": {},
            "priority": "medium",
            "notes": "Demo request for volunteer assignment walkthrough",
        }
    )

    asgn = asgn_repo.create_assignment(
        {
            "plan_id": "plan-demo-volunteer",
            "request_id": req["request_id"],
            "source_organisation_id": src,
            "destination_organisation_id": DEST,
            "items": [
                {
                    "inventory_id": inv_id,
                    "category": cat,
                    "quantity": QTY,
                }
            ],
            "deadline": None,
        }
    )

    print("OK demo assignment ready")
    print("  assignment_id:", asgn["assignment_id"])
    print("  status: open")
    print("  items:", f"{QTY}× {cat}")
    print("  source:", src, "→ dest:", DEST)
    print("  inventory_id:", inv_id, "reserved +=", QTY)
    print("  request_id:", req["request_id"])
    print("Volunteer: Open tab → Claim → Confirm Pickup → Deliver")


if __name__ == "__main__":
    main()
