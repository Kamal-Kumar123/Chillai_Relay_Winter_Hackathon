"""Reset and re-seed demo data."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.config import settings
from app.repositories.dynamodb import get_dynamodb_resource, TABLE_DEFINITIONS


def reset():
    resource = get_dynamodb_resource()
    existing = [t.name for t in resource.tables.all()]

    for table_name in TABLE_DEFINITIONS:
        full_name = settings.get_table_name(table_name)
        if full_name in existing:
            print(f"Deleting {full_name}...")
            resource.Table(full_name).delete()
            resource.Table(full_name).wait_until_not_exists()
            print(f"  Deleted: {full_name}")

    print("\nAll tables deleted. Run seed_demo_data.py to re-seed.")


if __name__ == "__main__":
    if input("This will DELETE all data. Continue? (yes/no): ").strip().lower() == "yes":
        reset()
    else:
        print("Cancelled.")
