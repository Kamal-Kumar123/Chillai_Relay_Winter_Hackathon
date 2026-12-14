"""Benchmark greedy vs CP-SAT allocation."""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.repositories.dynamodb import create_tables
from app.repositories import requests as req_repo
from app.repositories import inventory as inv_repo
from app.optimisation.greedy import greedy_allocate
from app.optimisation.cp_sat import cpsat_allocate


def main():
    create_tables()
    requests = req_repo.list_requests(status="confirmed")
    inventory = inv_repo.get_available_inventory()

    if not requests or not inventory:
        print("No data for benchmark. Run seed_demo_data.py first.")
        return

    print(f"Requests: {len(requests)}, Inventory items: {len(inventory)}")
    print()

    start = time.time()
    greedy = greedy_allocate(requests, inventory)
    greedy_time = time.time() - start

    start = time.time()
    cpsat = cpsat_allocate(requests, inventory)
    cpsat_time = time.time() - start

    greedy_total = sum(a["quantity"] for a in greedy["allocations"])
    cpsat_total = sum(a["quantity"] for a in cpsat["allocations"])

    print("=== Benchmark Results ===")
    print(f"Greedy: {greedy_total} items allocated in {greedy_time*1000:.1f}ms, {len(greedy['shortages'])} shortages")
    print(f"CP-SAT: {cpsat_total} items allocated in {cpsat_time*1000:.1f}ms, {len(cpsat['shortages'])} shortages ({cpsat['solver_status']})")
    if greedy_total > 0:
        improvement = (cpsat_total - greedy_total) / greedy_total * 100
        print(f"Improvement: {improvement:+.1f}%")


if __name__ == "__main__":
    main()
