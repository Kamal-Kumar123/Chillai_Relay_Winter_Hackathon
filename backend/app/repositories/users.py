"""Users repository — persisted roles and coordinator access requests."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from boto3.dynamodb.conditions import Attr

from app.core.config import settings
from app.core.errors import NotFoundError
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("Users"))


def _serialize(v: Any) -> Any:
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return Decimal(str(v))
    if isinstance(v, dict):
        return {k: _serialize(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_serialize(i) for i in v]
    return v


def _deserialize(v: Any) -> Any:
    if isinstance(v, Decimal):
        return int(v) if v == int(v) else float(v)
    if isinstance(v, dict):
        return {k: _deserialize(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_deserialize(i) for i in v]
    return v


def get_user(user_id: str) -> Optional[Dict[str, Any]]:
    resp = _table().get_item(Key={"user_id": user_id})
    item = resp.get("Item")
    return _deserialize(item) if item else None


def upsert_user(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    existing = get_user(data["user_id"])
    item = {
        **(existing or {}),
        **data,
        "updated_at": now,
    }
    if not existing:
        item["created_at"] = now
    if "coordinator_request_status" not in item:
        item["coordinator_request_status"] = "none"
    _table().put_item(Item=_serialize(item))
    return item


def list_pending_coordinator_requests() -> List[Dict[str, Any]]:
    resp = _table().scan(
        FilterExpression=Attr("coordinator_request_status").eq("pending"),
    )
    return [_deserialize(i) for i in resp.get("Items", [])]


def list_users_by_role(role: str) -> List[Dict[str, Any]]:
    resp = _table().scan(FilterExpression=Attr("role").eq(role))
    users = [_deserialize(i) for i in resp.get("Items", [])]
    users.sort(key=lambda u: (u.get("display_name") or u.get("email") or u.get("user_id") or ""))
    return users


def set_coordinator_request(user_id: str, status: str) -> Dict[str, Any]:
    user = get_user(user_id)
    if not user:
        raise NotFoundError("User", user_id)
    now = datetime.now(timezone.utc).isoformat()
    user["coordinator_request_status"] = status
    user["coordinator_request_at"] = now
    user["updated_at"] = now
    _table().put_item(Item=_serialize(user))
    return user


def promote_to_coordinator(user_id: str) -> Dict[str, Any]:
    user = get_user(user_id)
    if not user:
        raise NotFoundError("User", user_id)
    now = datetime.now(timezone.utc).isoformat()
    user["role"] = "coordinator"
    user["organisation_id"] = "org-coord-1"
    user["coordinator_request_status"] = "approved"
    user["coordinator_approved_at"] = now
    user["updated_at"] = now
    _table().put_item(Item=_serialize(user))
    return user


def reject_coordinator_request(user_id: str) -> Dict[str, Any]:
    user = get_user(user_id)
    if not user:
        raise NotFoundError("User", user_id)
    now = datetime.now(timezone.utc).isoformat()
    user["coordinator_request_status"] = "rejected"
    user["updated_at"] = now
    _table().put_item(Item=_serialize(user))
    return user
