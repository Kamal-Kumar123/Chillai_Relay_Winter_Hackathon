"""Allocation plans repository."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.errors import NotFoundError, StaleVersionError
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("AllocationPlans"))


def _serialize_value(v):
    if isinstance(v, (int, float)):
        return Decimal(str(v))
    if isinstance(v, dict):
        return {k: _serialize_value(val) for k, val in v.items()}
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


def create_plan(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    item = {
        "plan_id": f"plan-{uuid.uuid4().hex[:12]}",
        "algorithm": data.get("algorithm", "greedy"),
        "solver_status": data.get("solver_status", "pending"),
        "input_snapshot": data.get("input_snapshot", {}),
        "allocations": data.get("allocations", []),
        "shortages": data.get("shortages", []),
        "objective_metrics": data.get("objective_metrics", {}),
        "explanation": data.get("explanation"),
        "status": "pending_approval",
        "version": 1,
        "approved_by": None,
        "created_at": now,
        "updated_at": now,
    }
    _table().put_item(Item=_serialize_value(item))
    return item


def get_plan(plan_id: str) -> Dict[str, Any]:
    resp = _table().get_item(Key={"plan_id": plan_id}, ConsistentRead=True)
    item = resp.get("Item")
    if not item:
        raise NotFoundError("AllocationPlan", plan_id)
    return _deserialize_value(item)


def list_plans(status: Optional[str] = None) -> List[Dict[str, Any]]:
    if status:
        resp = _table().query(
            IndexName="status-index",
            KeyConditionExpression="#s = :status",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":status": status},
        )
    else:
        resp = _table().scan()
    return [_deserialize_value(i) for i in resp.get("Items", [])]


def update_plan(plan_id: str, updates: Dict[str, Any], expected_version: int) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    expr_parts = ["#v = #v + :one", "updated_at = :now"]
    expr_names = {"#v": "version"}
    expr_values = {":one": Decimal("1"), ":now": now, ":ev": Decimal(str(expected_version))}

    for key, val in updates.items():
        if key in ("version", "plan_id"):
            continue
        safe = f"#{key}"
        expr_names[safe] = key
        expr_values[f":{key}"] = _serialize_value(val)
        expr_parts.append(f"{safe} = :{key}")

    try:
        resp = _table().update_item(
            Key={"plan_id": plan_id},
            UpdateExpression="SET " + ", ".join(expr_parts),
            ConditionExpression="#v = :ev",
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
            ReturnValues="ALL_NEW",
        )
        return _deserialize_value(resp["Attributes"])
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise StaleVersionError("AllocationPlan")
        raise
