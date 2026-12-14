"""Weather snapshots repository."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.logging import logger
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("WeatherSnapshots"))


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


def save_snapshot(data: Dict[str, Any]) -> Dict[str, Any]:
    _table().put_item(Item=_serialize_value(data))
    return data


def get_snapshot(location_id: str) -> Optional[Dict[str, Any]]:
    resp = _table().get_item(Key={"location_id": location_id})
    item = resp.get("Item")
    if not item:
        return None
    return _deserialize_value(item)


def list_snapshots() -> List[Dict[str, Any]]:
    resp = _table().scan()
    return [_deserialize_value(i) for i in resp.get("Items", [])]
