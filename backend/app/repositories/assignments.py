"""Assignments repository."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.errors import (
    AssignmentAlreadyClaimedError,
    NotFoundError,
    StaleVersionError,
    ValidationError,
)
from app.core.logging import logger
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("Assignments"))


def _serialize_value(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return Decimal(str(v))
    if isinstance(v, dict):
        return {k: _serialize_value(val) for k, val in v.items() if val is not None}
    if isinstance(v, list):
        return [_serialize_value(i) for i in v]
    return v


def _deserialize_value(v):
    if isinstance(v, Decimal):
        return int(v) if v == int(v) else float(v)
    if isinstance(v, dict):
        return {k: _deserialize_value(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_deserialize_value(i) for i in v]
    return v


def create_assignment(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    item = {
        "assignment_id": f"asgn-{uuid.uuid4().hex[:12]}",
        "plan_id": data["plan_id"],
        "request_id": data["request_id"],
        "source_organisation_id": data["source_organisation_id"],
        "destination_organisation_id": data["destination_organisation_id"],
        "volunteer_id": None,
        "items": data.get("items", []),
        "status": "open",
        "deadline": data.get("deadline"),
        "picked_up_at": None,
        "delivered_at": None,
        "confirmed_at": None,
        "version": 1,
        "created_at": now,
        "updated_at": now,
    }
    # DynamoDB rejects explicit nulls from boto3 resource — drop None fields
    payload = {k: v for k, v in item.items() if v is not None}
    _table().put_item(Item=_serialize_value(payload))
    return item


def get_assignment(assignment_id: str) -> Dict[str, Any]:
    resp = _table().get_item(Key={"assignment_id": assignment_id}, ConsistentRead=True)
    item = resp.get("Item")
    if not item:
        raise NotFoundError("Assignment", assignment_id)
    return _deserialize_value(item)


def list_assignments(
    status: Optional[str] = None,
    volunteer_id: Optional[str] = None,
    plan_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    if volunteer_id:
        resp = _table().query(
            IndexName="volunteer_id-index",
            KeyConditionExpression="volunteer_id = :vid",
            ExpressionAttributeValues={":vid": volunteer_id},
        )
    elif status:
        resp = _table().query(
            IndexName="status-index",
            KeyConditionExpression="#s = :status",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":status": status},
        )
    elif plan_id:
        resp = _table().query(
            IndexName="plan_id-index",
            KeyConditionExpression="plan_id = :pid",
            ExpressionAttributeValues={":pid": plan_id},
        )
    else:
        resp = _table().scan()
    return [_deserialize_value(i) for i in resp.get("Items", [])]


def claim_assignment(assignment_id: str, volunteer_id: str) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    try:
        resp = _table().update_item(
            Key={"assignment_id": assignment_id},
            UpdateExpression=(
                "SET volunteer_id = :vid, #s = :claimed, "
                "#v = #v + :one, updated_at = :now"
            ),
            ConditionExpression="#s = :open",
            ExpressionAttributeNames={"#s": "status", "#v": "version"},
            ExpressionAttributeValues={
                ":vid": volunteer_id,
                ":claimed": "claimed",
                ":open": "open",
                ":one": Decimal("1"),
                ":now": now,
            },
            ReturnValues="ALL_NEW",
        )
        return _deserialize_value(resp["Attributes"])
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise AssignmentAlreadyClaimedError()
        raise


VALID_TRANSITIONS = {
    "open": {"claimed", "cancelled"},
    "claimed": {"picked_up", "cancelled", "disrupted"},
    "picked_up": {"delivered", "disrupted"},
    "delivered": {"receipt_confirmed"},
}


def transition_assignment(
    assignment_id: str, new_status: str, expected_version: int, extra_updates: Optional[Dict] = None
) -> Dict[str, Any]:
    assignment = get_assignment(assignment_id)
    current = assignment["status"]
    allowed = VALID_TRANSITIONS.get(current, set())
    if new_status not in allowed:
        raise ValidationError(
            f"Cannot transition from '{current}' to '{new_status}'. "
            f"Allowed: {allowed}"
        )

    now = datetime.now(timezone.utc).isoformat()
    expr_parts = ["#s = :new_status", "#v = #v + :one", "updated_at = :now"]
    expr_names = {"#s": "status", "#v": "version"}
    expr_values = {
        ":new_status": new_status,
        ":one": Decimal("1"),
        ":now": now,
        ":ev": Decimal(str(expected_version)),
        ":current": current,
    }

    if new_status == "picked_up":
        expr_parts.append("picked_up_at = :ts")
        expr_values[":ts"] = now
    elif new_status == "delivered":
        expr_parts.append("delivered_at = :ts")
        expr_values[":ts"] = now
    elif new_status == "receipt_confirmed":
        expr_parts.append("confirmed_at = :ts")
        expr_values[":ts"] = now

    if extra_updates:
        for k, v in extra_updates.items():
            safe = f"#{k}"
            expr_names[safe] = k
            expr_values[f":{k}"] = _serialize_value(v)
            expr_parts.append(f"{safe} = :{k}")

    try:
        resp = _table().update_item(
            Key={"assignment_id": assignment_id},
            UpdateExpression="SET " + ", ".join(expr_parts),
            ConditionExpression="#v = :ev AND #s = :current",
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
            ReturnValues="ALL_NEW",
        )
        return _deserialize_value(resp["Attributes"])
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise StaleVersionError("Assignment")
        raise
