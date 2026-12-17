"""Inventory repository."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.errors import NotFoundError, StaleVersionError, ValidationError
from app.core.logging import logger
from app.repositories.dynamodb import get_dynamodb_resource


def _table():
    return get_dynamodb_resource().Table(settings.get_table_name("Inventory"))


def _serialize(item: Dict[str, Any]) -> Dict[str, Any]:
    result = {}
    for k, v in item.items():
        if isinstance(v, float):
            result[k] = Decimal(str(v))
        elif isinstance(v, int):
            result[k] = Decimal(str(v))
        else:
            result[k] = v
    return result


def _deserialize(item: Dict[str, Any]) -> Dict[str, Any]:
    result = {}
    for k, v in item.items():
        if isinstance(v, Decimal):
            result[k] = int(v) if v == int(v) else float(v)
        else:
            result[k] = v
    return result


def create_inventory(data: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    item = {
        "inventory_id": f"inv-{uuid.uuid4().hex[:12]}",
        "organisation_id": data["organisation_id"],
        "category": data["category"],
        "size": data.get("size", "one_size"),
        "beneficiary_group": data.get("beneficiary_group", "any"),
        "condition": data.get("condition", "new"),
        "total_accepted_quantity": data["total_accepted_quantity"],
        "available_quantity": data["total_accepted_quantity"],
        "reserved_quantity": 0,
        "dispatched_quantity": 0,
        "delivered_quantity": 0,
        "withdrawn_quantity": 0,
        "centre_name": (data.get("centre_name") or "").strip(),
        "location_name": (data.get("location_name") or "").strip(),
        "donor_name": (data.get("donor_name") or "").strip(),
        "version": 1,
        "created_at": now,
        "updated_at": now,
    }
    _table().put_item(Item=_serialize(item))
    return item


def get_inventory(inventory_id: str) -> Dict[str, Any]:
    resp = _table().get_item(Key={"inventory_id": inventory_id}, ConsistentRead=True)
    item = resp.get("Item")
    if not item:
        raise NotFoundError("Inventory", inventory_id)
    return _deserialize(item)


def list_inventory(
    organisation_id: Optional[str] = None,
    category: Optional[str] = None,
    location_name: Optional[str] = None,
) -> List[Dict[str, Any]]:
    if organisation_id:
        resp = _table().query(
            IndexName="organisation_id-index",
            KeyConditionExpression="organisation_id = :oid",
            ExpressionAttributeValues={":oid": organisation_id},
        )
    else:
        resp = _table().scan()

    items = [_deserialize(i) for i in resp.get("Items", [])]
    if category:
        items = [i for i in items if i["category"] == category]
    if location_name:
        loc = location_name.strip().lower()
        items = [
            i for i in items
            if loc in (i.get("location_name") or "").lower()
            or loc in (i.get("centre_name") or "").lower()
        ]
    return items


def update_inventory(inventory_id: str, updates: Dict[str, Any], expected_version: int) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    expr_parts = ["#v = #v + :one", "updated_at = :now"]
    expr_names = {"#v": "version"}
    expr_values = {":one": Decimal("1"), ":now": now, ":ev": Decimal(str(expected_version))}

    for key, val in updates.items():
        if key in ("version", "inventory_id"):
            continue
        safe_key = f"#{key}"
        expr_names[safe_key] = key
        if isinstance(val, (int, float)):
            expr_values[f":{key}"] = Decimal(str(val))
        else:
            expr_values[f":{key}"] = val
        expr_parts.append(f"{safe_key} = :{key}")

    try:
        resp = _table().update_item(
            Key={"inventory_id": inventory_id},
            UpdateExpression="SET " + ", ".join(expr_parts),
            ConditionExpression="#v = :ev",
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
            ReturnValues="ALL_NEW",
        )
        return _deserialize(resp["Attributes"])
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise StaleVersionError("Inventory")
        raise


def withdraw_inventory(inventory_id: str, quantity: int, expected_version: int) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    try:
        resp = _table().update_item(
            Key={"inventory_id": inventory_id},
            UpdateExpression=(
                "SET available_quantity = available_quantity - :qty, "
                "withdrawn_quantity = withdrawn_quantity + :qty, "
                "#v = #v + :one, updated_at = :now"
            ),
            ConditionExpression="#v = :ev AND available_quantity >= :qty",
            ExpressionAttributeNames={"#v": "version"},
            ExpressionAttributeValues={
                ":qty": Decimal(str(quantity)),
                ":one": Decimal("1"),
                ":now": now,
                ":ev": Decimal(str(expected_version)),
            },
            ReturnValues="ALL_NEW",
        )
        return _deserialize(resp["Attributes"])
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise ValidationError("Insufficient available quantity or version conflict.")
        raise


def get_available_inventory() -> List[Dict[str, Any]]:
    resp = _table().scan(
        FilterExpression="available_quantity > :zero AND #cond <> :damaged",
        ExpressionAttributeNames={"#cond": "condition"},
        ExpressionAttributeValues={":zero": Decimal("0"), ":damaged": "damaged"},
    )
    return [_deserialize(i) for i in resp.get("Items", [])]
