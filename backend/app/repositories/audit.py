"""Audit events repository."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("AuditEvents"))


def _deserialize_value(v):
    if isinstance(v, Decimal):
        return int(v) if v == int(v) else float(v)
    if isinstance(v, dict):
        return {k: _deserialize_value(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_deserialize_value(i) for i in v]
    return v


def _serialize_value(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return Decimal(str(v))
    if isinstance(v, dict):
        return {k: _serialize_value(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_serialize_value(i) for i in v]
    return v


def record_event(
    actor_id: str,
    action: str,
    entity_type: str,
    entity_id: str,
    correlation_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    item = {
        "event_id": f"evt-{uuid.uuid4().hex[:12]}",
        "actor_id": actor_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "correlation_id": correlation_id or str(uuid.uuid4()),
        "metadata": _serialize_value(metadata or {}),
    }
    _table().put_item(Item=item)
    return item


def list_events(entity_type: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
    if entity_type:
        resp = _table().scan(
            FilterExpression="entity_type = :et",
            ExpressionAttributeValues={":et": entity_type},
            Limit=limit,
        )
    else:
        resp = _table().scan(Limit=limit)
    return [_deserialize_value(i) for i in resp.get("Items", [])]
