"""Notifications repository."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("Notifications"))


def _deserialize_value(v):
    if isinstance(v, Decimal):
        return int(v) if v == int(v) else float(v)
    if isinstance(v, dict):
        return {k: _deserialize_value(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_deserialize_value(i) for i in v]
    return v


def create_notification(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    item = {
        "notification_id": f"notif-{uuid.uuid4().hex[:12]}",
        "recipient_id": data["recipient_id"],
        "type": data["type"],
        "message": data["message"],
        "related_entity_id": data.get("related_entity_id"),
        "status": "unread",
        "created_at": now,
    }
    _table().put_item(Item=item)
    return item


def list_notifications(recipient_id: str) -> List[Dict[str, Any]]:
    resp = _table().query(
        IndexName="recipient_id-index",
        KeyConditionExpression="recipient_id = :rid",
        ExpressionAttributeValues={":rid": recipient_id},
    )
    return [_deserialize_value(i) for i in resp.get("Items", [])]


def mark_read(notification_id: str) -> Dict[str, Any]:
    resp = _table().update_item(
        Key={"notification_id": notification_id},
        UpdateExpression="SET #s = :read",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":read": "read"},
        ReturnValues="ALL_NEW",
    )
    return _deserialize_value(resp["Attributes"])
