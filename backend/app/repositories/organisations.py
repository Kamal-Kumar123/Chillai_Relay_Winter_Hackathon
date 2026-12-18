"""Organisations repository."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.errors import NotFoundError
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("Organisations"))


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


def _deserialize_value(v):
    if isinstance(v, Decimal):
        return int(v) if v == int(v) else float(v)
    if isinstance(v, dict):
        return {k: _deserialize_value(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_deserialize_value(i) for i in v]
    return v


def create_organisation(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    item = {**data, "created_at": now}
    _table().put_item(Item=_serialize_value(item))
    return item


def get_organisation(org_id: str) -> Dict[str, Any]:
    resp = _table().get_item(Key={"organisation_id": org_id})
    item = resp.get("Item")
    if not item:
        raise NotFoundError("Organisation", org_id)
    return _deserialize_value(item)


def list_organisations() -> List[Dict[str, Any]]:
    resp = _table().scan()
    return [_deserialize_value(i) for i in resp.get("Items", [])]


def update_organisation(org_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Merge fields onto an existing organisation (full put)."""
    current = get_organisation(org_id)
    merged = {**current, **updates, "organisation_id": org_id}
    _table().put_item(Item=_serialize_value(merged))
    return _deserialize_value(merged)
