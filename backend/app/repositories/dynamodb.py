"""DynamoDB client and table management."""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.logging import logger

_client = None
_resource = None


def get_dynamodb_client():
    global _client
    if _client is None:
        kwargs = {
            "region_name": settings.AWS_REGION,
        }
        if settings.DYNAMODB_ENDPOINT_URL:
            kwargs["endpoint_url"] = settings.DYNAMODB_ENDPOINT_URL
            kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
            kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY
        _client = boto3.client("dynamodb", **kwargs)
    return _client


def get_dynamodb_resource():
    global _resource
    if _resource is None:
        kwargs = {
            "region_name": settings.AWS_REGION,
        }
        if settings.DYNAMODB_ENDPOINT_URL:
            kwargs["endpoint_url"] = settings.DYNAMODB_ENDPOINT_URL
            kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
            kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY
        _resource = boto3.resource("dynamodb", **kwargs)
    return _resource


TABLE_DEFINITIONS = {
    "Users": {
        "KeySchema": [{"AttributeName": "user_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "user_id", "AttributeType": "S"}],
    },
    "Organisations": {
        "KeySchema": [{"AttributeName": "organisation_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "organisation_id", "AttributeType": "S"}],
    },
    "Inventory": {
        "KeySchema": [{"AttributeName": "inventory_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "inventory_id", "AttributeType": "S"},
            {"AttributeName": "organisation_id", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "organisation_id-index",
                "KeySchema": [{"AttributeName": "organisation_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            }
        ],
    },
    "ReliefRequests": {
        "KeySchema": [{"AttributeName": "request_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "request_id", "AttributeType": "S"},
            {"AttributeName": "organisation_id", "AttributeType": "S"},
            {"AttributeName": "status", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "organisation_id-index",
                "KeySchema": [{"AttributeName": "organisation_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "status-index",
                "KeySchema": [{"AttributeName": "status", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
    },
    "AllocationPlans": {
        "KeySchema": [{"AttributeName": "plan_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "plan_id", "AttributeType": "S"},
            {"AttributeName": "status", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "status-index",
                "KeySchema": [{"AttributeName": "status", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
    },
    "Assignments": {
        "KeySchema": [{"AttributeName": "assignment_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "assignment_id", "AttributeType": "S"},
            {"AttributeName": "volunteer_id", "AttributeType": "S"},
            {"AttributeName": "status", "AttributeType": "S"},
            {"AttributeName": "plan_id", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "volunteer_id-index",
                "KeySchema": [{"AttributeName": "volunteer_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "status-index",
                "KeySchema": [{"AttributeName": "status", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "plan_id-index",
                "KeySchema": [{"AttributeName": "plan_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
    },
    "WeatherSnapshots": {
        "KeySchema": [{"AttributeName": "location_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "location_id", "AttributeType": "S"}],
    },
    "Notifications": {
        "KeySchema": [{"AttributeName": "notification_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "notification_id", "AttributeType": "S"},
            {"AttributeName": "recipient_id", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "recipient_id-index",
                "KeySchema": [{"AttributeName": "recipient_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
    },
    "AuditEvents": {
        "KeySchema": [{"AttributeName": "event_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "event_id", "AttributeType": "S"}],
    },
    "IdempotencyRecords": {
        "KeySchema": [{"AttributeName": "idempotency_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "idempotency_id", "AttributeType": "S"}],
    },
    "ReplanningProposals": {
        "KeySchema": [{"AttributeName": "proposal_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "proposal_id", "AttributeType": "S"}],
    },
}


def create_tables():
    resource = get_dynamodb_resource()
    existing = [t.name for t in resource.tables.all()]

    for table_name, definition in TABLE_DEFINITIONS.items():
        full_name = settings.get_table_name(table_name)
        if full_name in existing:
            logger.info(f"Table {full_name} already exists")
            continue

        params = {
            "TableName": full_name,
            "KeySchema": definition["KeySchema"],
            "AttributeDefinitions": definition["AttributeDefinitions"],
            "BillingMode": "PAY_PER_REQUEST",
        }

        if "GlobalSecondaryIndexes" in definition:
            gsis = []
            for gsi in definition["GlobalSecondaryIndexes"]:
                gsis.append({
                    **gsi,
                    "Projection": gsi.get("Projection", {"ProjectionType": "ALL"}),
                })
            params["GlobalSecondaryIndexes"] = gsis

        try:
            resource.create_table(**params)
            logger.info(f"Created table {full_name}")
        except ClientError as e:
            if e.response["Error"]["Code"] == "ResourceInUseException":
                logger.info(f"Table {full_name} already exists")
            else:
                raise

    time.sleep(1)
    logger.info("All DynamoDB tables created")


async def check_dynamodb_health() -> Dict[str, Any]:
    try:
        start = time.time()
        client = get_dynamodb_client()
        client.list_tables(Limit=1)
        latency = (time.time() - start) * 1000
        return {"status": "healthy", "latency_ms": round(latency, 2)}
    except Exception as e:
        return {"status": "unhealthy", "message": str(e)}
