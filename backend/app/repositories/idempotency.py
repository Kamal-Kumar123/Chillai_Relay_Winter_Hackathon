"""Idempotency records repository."""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional

from botocore.exceptions import ClientError

from app.core.config import settings
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("IdempotencyRecords"))


def check_idempotency(idempotency_id: str) -> Optional[Dict[str, Any]]:
    resp = _table().get_item(Key={"idempotency_id": idempotency_id})
    item = resp.get("Item")
    if item:
        expires = item.get("expires_at", "")
        if expires and datetime.fromisoformat(expires) < datetime.now(timezone.utc):
            return None
        return item
    return None


def record_idempotency(
    idempotency_id: str,
    actor_id: str,
    operation: str,
    request_hash: str,
    result_reference: str,
    ttl_hours: int = 24,
) -> Dict[str, Any]:
    now = datetime.now(timezone.utc)
    item = {
        "idempotency_id": idempotency_id,
        "actor_id": actor_id,
        "operation": operation,
        "request_hash": request_hash,
        "result_reference": result_reference,
        "created_at": now.isoformat(),
        "expires_at": (now + timedelta(hours=ttl_hours)).isoformat(),
    }
    try:
        _table().put_item(
            Item=item,
            ConditionExpression="attribute_not_exists(idempotency_id)",
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            existing = check_idempotency(idempotency_id)
            if existing:
                return existing
        raise
    return item


def compute_request_hash(data: Dict[str, Any]) -> str:
    import json
    raw = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()
