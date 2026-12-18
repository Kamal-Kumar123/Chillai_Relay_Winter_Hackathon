"""Wipe operational DynamoDB data for a clean demo. Keeps Users + Organisations."""
from __future__ import annotations

import sys
from pathlib import Path

# Allow `python scripts/reset_ops_data.py` from backend/
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import settings
from app.repositories.dynamodb import TABLE_DEFINITIONS, get_dynamodb_resource

KEEP = {"Users", "Organisations"}

# Primary key attribute per table (from TABLE_DEFINITIONS)
KEY_ATTR = {
    name: definition["KeySchema"][0]["AttributeName"]
    for name, definition in TABLE_DEFINITIONS.items()
}


def _clear_table(name: str) -> int:
    table = get_dynamodb_resource().Table(settings.get_table_name(name))
    key_name = KEY_ATTR[name]
    deleted = 0
    scan_kwargs = {"ProjectionExpression": key_name}
    while True:
        resp = table.scan(**scan_kwargs)
        items = resp.get("Items") or []
        with table.batch_writer() as batch:
            for item in items:
                batch.delete_item(Key={key_name: item[key_name]})
                deleted += 1
        last = resp.get("LastEvaluatedKey")
        if not last:
            break
        scan_kwargs["ExclusiveStartKey"] = last
    return deleted


def main() -> None:
    print(f"endpoint={settings.DYNAMODB_ENDPOINT_URL} prefix={settings.DYNAMODB_TABLE_PREFIX}")
    totals = {}
    for name in TABLE_DEFINITIONS:
        if name in KEEP:
            print(f"KEEP  {name}")
            continue
        n = _clear_table(name)
        totals[name] = n
        print(f"WIPED {name}: {n}")
    print("done", totals)


if __name__ == "__main__":
    main()
