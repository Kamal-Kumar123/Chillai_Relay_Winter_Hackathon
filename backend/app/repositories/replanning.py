"""Replanning proposals repository."""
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
    return get_dynamodb_resource().Table(settings.get_table_name("ReplanningProposals"))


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


def create_proposal(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    item = {
        "proposal_id": f"replan-{uuid.uuid4().hex[:12]}",
        **data,
        "status": "pending",
        "created_at": now,
    }
    payload = {k: v for k, v in item.items() if v is not None}
    _table().put_item(Item=_serialize_value(payload))
    return item


def get_proposal(proposal_id: str) -> Dict[str, Any]:
    resp = _table().get_item(Key={"proposal_id": proposal_id})
    item = resp.get("Item")
    if not item:
        raise NotFoundError("ReplanningProposal", proposal_id)
    return _deserialize_value(item)


def list_proposals() -> List[Dict[str, Any]]:
    resp = _table().scan()
    return [_deserialize_value(i) for i in resp.get("Items", [])]


def update_proposal_status(proposal_id: str, status: str, approved_by: Optional[str] = None) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    expr = "SET #s = :status, updated_at = :now"
    names = {"#s": "status"}
    values = {":status": status, ":now": now}

    if approved_by:
        expr += ", approved_by = :ab"
        values[":ab"] = approved_by

    resp = _table().update_item(
        Key={"proposal_id": proposal_id},
        UpdateExpression=expr,
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
        ReturnValues="ALL_NEW",
    )
    return _deserialize_value(resp["Attributes"])
