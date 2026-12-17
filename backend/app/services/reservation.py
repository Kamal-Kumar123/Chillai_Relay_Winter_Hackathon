"""Atomic reservation service using DynamoDB transactions."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List

from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.errors import (
    TransactionConflictError,
    ValidationError,
    StaleVersionError,
)
from app.core.logging import logger
from app.repositories.dynamodb import get_dynamodb_client
from app.repositories import plans as plans_repo
from app.repositories import requests as req_repo
from app.repositories import inventory as inv_repo
from app.repositories import assignments as asgn_repo
from app.repositories import audit as audit_repo
from app.repositories import notifications as notif_repo
from app.repositories import idempotency as idem_repo


def approve_allocation(plan_id: str, actor_id: str, idempotency_key: str = None) -> Dict[str, Any]:
    if idempotency_key:
        existing = idem_repo.check_idempotency(idempotency_key)
        if existing:
            logger.info(f"Idempotent replay for {idempotency_key}")
            return {"status": "already_processed", "result": existing.get("result_reference")}

    plan = plans_repo.get_plan(plan_id)
    if plan["status"] != "pending_approval":
        raise ValidationError(f"Plan status is '{plan['status']}', expected 'pending_approval'")

    allocations = plan.get("allocations", [])
    if not allocations:
        raise ValidationError("Plan has no allocations to approve.")

    inv_updates: Dict[str, Dict[str, int]] = {}
    req_updates: Dict[str, Dict[str, int]] = {}

    for alloc in allocations:
        inv_id = alloc["inventory_id"]
        req_id = alloc["request_id"]
        qty = alloc["quantity"]

        if qty <= 0:
            continue

        if inv_id not in inv_updates:
            inv_updates[inv_id] = {"reserve": 0}
        inv_updates[inv_id]["reserve"] += qty

        if req_id not in req_updates:
            req_updates[req_id] = {}
        cat = alloc.get("category", "unknown")
        req_updates[req_id][cat] = req_updates[req_id].get(cat, 0) + qty

    for inv_id, upd in inv_updates.items():
        inv = inv_repo.get_inventory(inv_id)
        if inv["available_quantity"] < upd["reserve"]:
            raise ValidationError(
                f"Insufficient inventory {inv_id}: "
                f"available={inv['available_quantity']}, needed={upd['reserve']}"
            )

    for req_id in req_updates:
        req = req_repo.get_request(req_id)
        if req["status"] not in ("confirmed", "partially_allocated"):
            raise ValidationError(f"Request {req_id} status '{req['status']}' is not eligible")

    client = get_dynamodb_client()
    now = datetime.now(timezone.utc).isoformat()
    transact_items = []

    plan_table = settings.get_table_name("AllocationPlans")
    transact_items.append({
        "Update": {
            "TableName": plan_table,
            "Key": {"plan_id": {"S": plan_id}},
            "UpdateExpression": "SET #s = :approved, approved_by = :actor, #v = #v + :one, updated_at = :now",
            "ConditionExpression": "#v = :ev AND #s = :pending",
            "ExpressionAttributeNames": {"#s": "status", "#v": "version"},
            "ExpressionAttributeValues": {
                ":approved": {"S": "approved"},
                ":actor": {"S": actor_id},
                ":one": {"N": "1"},
                ":now": {"S": now},
                ":ev": {"N": str(plan["version"])},
                ":pending": {"S": "pending_approval"},
            },
        }
    })

    inv_table = settings.get_table_name("Inventory")
    for inv_id, upd in inv_updates.items():
        inv = inv_repo.get_inventory(inv_id)
        transact_items.append({
            "Update": {
                "TableName": inv_table,
                "Key": {"inventory_id": {"S": inv_id}},
                "UpdateExpression": (
                    "SET available_quantity = available_quantity - :qty, "
                    "reserved_quantity = reserved_quantity + :qty, "
                    "#v = #v + :one, updated_at = :now"
                ),
                "ConditionExpression": "#v = :ev AND available_quantity >= :qty",
                "ExpressionAttributeNames": {"#v": "version"},
                "ExpressionAttributeValues": {
                    ":qty": {"N": str(upd["reserve"])},
                    ":one": {"N": "1"},
                    ":now": {"S": now},
                    ":ev": {"N": str(inv["version"])},
                },
            }
        })

    req_table = settings.get_table_name("ReliefRequests")
    for req_id, cats in req_updates.items():
        req = req_repo.get_request(req_id)
        new_alloc = {**req.get("allocated_quantities", {})}
        for cat, qty in cats.items():
            new_alloc[cat] = new_alloc.get(cat, 0) + qty

        total_requested = sum(
            item.get("quantity", 0) for item in req.get("requested_items", [])
        )
        total_allocated = sum(new_alloc.values())
        new_status = "fully_allocated" if total_allocated >= total_requested else "partially_allocated"

        alloc_map = {}
        for cat, qty in new_alloc.items():
            alloc_map[cat] = {"M": {"amount": {"N": str(qty)}}}

        transact_items.append({
            "Update": {
                "TableName": req_table,
                "Key": {"request_id": {"S": req_id}},
                "UpdateExpression": (
                    "SET allocated_quantities = :alloc, #s = :ns, "
                    "#v = #v + :one, updated_at = :now"
                ),
                "ConditionExpression": "#v = :ev",
                "ExpressionAttributeNames": {"#s": "status", "#v": "version"},
                "ExpressionAttributeValues": {
                    ":alloc": {"M": alloc_map},
                    ":ns": {"S": new_status},
                    ":one": {"N": "1"},
                    ":now": {"S": now},
                    ":ev": {"N": str(req["version"])},
                },
            }
        })

    if len(transact_items) > 100:
        raise ValidationError(
            f"Transaction has {len(transact_items)} items, exceeding DynamoDB limit of 100. "
            "Please create smaller allocation plans."
        )

    try:
        client.transact_write_items(TransactItems=transact_items)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "TransactionCanceledException":
            reasons = e.response.get("CancellationReasons", [])
            logger.error(f"Transaction cancelled: {reasons}")
            raise TransactionConflictError(
                "Allocation approval failed due to concurrent modification. Please regenerate."
            )
        raise

    assignments_created = []
    grouped: Dict[str, Dict[str, List]] = {}
    for alloc in allocations:
        if alloc["quantity"] <= 0:
            continue
        inv = inv_repo.get_inventory(alloc["inventory_id"])
        key = f"{alloc['request_id']}_{inv['organisation_id']}"
        if key not in grouped:
            req = req_repo.get_request(alloc["request_id"])
            grouped[key] = {
                "plan_id": plan_id,
                "request_id": alloc["request_id"],
                "source_organisation_id": inv["organisation_id"],
                "destination_organisation_id": req["organisation_id"],
                "items": [],
                "deadline": req.get("deadline"),
            }
        grouped[key]["items"].append({
            "inventory_id": alloc["inventory_id"],
            "category": alloc["category"],
            "quantity": alloc["quantity"],
        })

    for asgn_data in grouped.values():
        assignment = asgn_repo.create_assignment(asgn_data)
        assignments_created.append(assignment)

        item_bits = ", ".join(
            f"{i.get('quantity')}× {i.get('category')}"
            for i in (asgn_data.get("items") or [])[:4]
        ) or "relief items"
        notif_repo.create_notification({
            "recipient_id": asgn_data["destination_organisation_id"],
            "type": "allocation_approved",
            "message": (
                f"Assignment {assignment['assignment_id']} created for your request "
                f"({item_bits}). Awaiting volunteer pickup."
            ),
            "related_entity_id": assignment["assignment_id"],
        })

    audit_repo.record_event(
        actor_id=actor_id,
        action="allocation_approved",
        entity_type="allocation_plan",
        entity_id=plan_id,
        metadata={
            "assignments_created": len(assignments_created),
            "inventory_items_updated": len(inv_updates),
        },
    )

    if idempotency_key:
        idem_repo.record_idempotency(
            idempotency_id=idempotency_key,
            actor_id=actor_id,
            operation="approve_allocation",
            request_hash=idem_repo.compute_request_hash({"plan_id": plan_id}),
            result_reference=plan_id,
        )

    return {
        "plan_id": plan_id,
        "status": "approved",
        "assignments_created": len(assignments_created),
        "assignment_ids": [a["assignment_id"] for a in assignments_created],
    }
