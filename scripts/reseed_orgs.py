"""Re-seed organisations only."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
from app.repositories import organisations as org_repo

DATA_DIR = Path(__file__).parent.parent / "data" / "demo"

with open(DATA_DIR / "organisations.json") as f:
    orgs = json.load(f)
for org in orgs:
    try:
        org_repo.create_organisation(org)
        print(f"Created: {org['name']}")
    except Exception as e:
        print(f"Skip {org['organisation_id']}: {e}")
