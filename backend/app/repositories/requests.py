"""Relief requests repository."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.errors import NotFoundError, StaleVersionError
from app.core.logging import logger
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("ReliefRequests"))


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


def create_request(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    item = {
        "request_id": f"req-{uuid.uuid4().hex[:12]}",
        "organisation_id": data["organisation_id"],
        "original_text": data.get("original_text"),
        "requested_items": data.get("requested_items", []),
        "requested_kits": data.get("requested_kits", []),
        "allocated_quantities": {},
        "fulfilled_quantities": {},
        "deadline": data.get("deadline"),
        "destination": data.get("destination"),
        "notes": data.get("notes"),
        "beneficiary_group": data.get("beneficiary_group", "any"),
        "priority_factors": data.get("priority_factors") or {},
        "priority_score": 0,
        "status": data.get("status", "pending_confirmation"),
        "version": 1,
        "created_at": now,
        "updated_at": now,
    }
    _table().put_item(Item=_serialize_value(item))
    return item


def get_request(request_id: str) -> Dict[str, Any]:
    resp = _table().get_item(Key={"request_id": request_id}, ConsistentRead=True)
    item = resp.get("Item")
    if not item:
        raise NotFoundError("ReliefRequest", request_id)
    return _deserialize_value(item)


def list_requests(
    organisation_id: Optional[str] = None,
    status: Optional[str] = None,
) -> List[Dict[str, Any]]:
    if status:
        resp = _table().query(
            IndexName="status-index",
            KeyConditionExpression="#s = :status",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":status": status},
        )
    elif organisation_id:
        resp = _table().query(
            IndexName="organisation_id-index",
            KeyConditionExpression="organisation_id = :oid",
            ExpressionAttributeValues={":oid": organisation_id},
        )
    else:
        resp = _table().scan()

    return [_deserialize_value(i) for i in resp.get("Items", [])]


def update_request(request_id: str, updates: Dict[str, Any], expected_version: int) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    expr_parts = ["#v = #v + :one", "updated_at = :now"]
    expr_names = {"#v": "version"}
    expr_values = {":one": Decimal("1"), ":now": now, ":ev": Decimal(str(expected_version))}

    for key, val in updates.items():
        if key in ("version", "request_id"):
            continue
        safe_key = f"#{key}"
        expr_names[safe_key] = key
        expr_values[f":{key}"] = _serialize_value(val)
        expr_parts.append(f"{safe_key} = :{key}")

    try:
        resp = _table().update_item(
            Key={"request_id": request_id},
            UpdateExpression="SET " + ", ".join(expr_parts),
            ConditionExpression="#v = :ev",
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
            ReturnValues="ALL_NEW",
        )
        return _deserialize_value(resp["Attributes"])
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise StaleVersionError("ReliefRequest")
        raise


def update_request_status(request_id: str, new_status: str, expected_version: int) -> Dict[str, Any]:
    return update_request(request_id, {"status": new_status}, expected_version)
