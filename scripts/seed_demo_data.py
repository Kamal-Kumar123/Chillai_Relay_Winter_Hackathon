"""Seed demonstration data into DynamoDB Local."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.repositories.dynamodb import create_tables
from app.repositories import organisations as org_repo
from app.repositories import inventory as inv_repo
from app.repositories import requests as req_repo

DATA_DIR = Path(__file__).parent.parent / "data" / "demo"


def seed():
    print("Creating tables...")
    create_tables()

    print("Seeding organisations...")
    with open(DATA_DIR / "organisations.json") as f:
        orgs = json.load(f)
    for org in orgs:
        try:
            org_repo.create_organisation(org)
            print(f"  Created: {org['name']}")
        except Exception as e:
            print(f"  Skip {org['organisation_id']}: {e}")

    print("Seeding inventory...")
    with open(DATA_DIR / "inventory.json") as f:
        items = json.load(f)
    for item in items:
        try:
            result = inv_repo.create_inventory(item)
            print(f"  Created: {result['inventory_id']} - {item['category']}")
        except Exception as e:
            print(f"  Skip: {e}")

    print("Seeding relief requests...")
    with open(DATA_DIR / "requests.json") as f:
        requests = json.load(f)
    for req in requests:
        try:
            result = req_repo.create_request(req)
            print(f"  Created: {result['request_id']} - {req['organisation_id']}")
        except Exception as e:
            print(f"  Skip: {e}")

    print("\nDemo data seeded successfully!")


if __name__ == "__main__":
    seed()
