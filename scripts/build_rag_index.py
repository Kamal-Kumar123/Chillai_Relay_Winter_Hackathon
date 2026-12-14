"""Build RAG index from knowledge documents."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.rag.ingestion import ingest_directory


def main():
    knowledge_dir = Path(__file__).parent.parent / "data" / "knowledge"
    if not knowledge_dir.exists():
        print(f"Knowledge directory not found: {knowledge_dir}")
        print("Creating with sample document...")
        knowledge_dir.mkdir(parents=True, exist_ok=True)

        sample = knowledge_dir / "winter_relief_guidelines_demo.txt"
        sample.write_text("""DEMONSTRATION WINTER RELIEF GUIDELINES
(This is a synthetic document for demonstration purposes only.
Not attributed to any real authority.)

PRIORITY POPULATIONS
1. Elderly individuals (65+) are at highest risk during extreme cold.
2. Children under 12 require appropriately sized winter clothing.
3. Persons with chronic health conditions need extra warmth.

WINTER KIT COMPOSITION
A standard winter kit should include:
- One warm blanket (preferably wool or thermal)
- One insulated jacket appropriate for the temperature range
- One pair of thermal socks
- Gloves and cap where available

DISTRIBUTION GUIDELINES
- Prioritize areas with severe weather forecasts
- Ensure equitable distribution across shelters
- Track all items from donation to delivery
- Maintain inventory records for accountability

WEATHER RESPONSE PROTOCOL
When severe snowfall is forecast:
1. Accelerate pending deliveries
2. Pre-position supplies at accessible locations
3. Coordinate with volunteer teams for safe routes
4. Delay non-urgent deliveries until conditions improve

DOCUMENTATION
All distributions should be documented with:
- Date and time of delivery
- Items delivered (type, quantity, size)
- Recipient organization
- Delivery volunteer
- Confirmation of receipt
""", encoding="utf-8")
        print(f"  Created sample: {sample.name}")

    results = ingest_directory(str(knowledge_dir))
    for r in results:
        print(f"  {r.get('status', 'unknown')}: {r.get('metadata', {}).get('filename', 'N/A')} "
              f"({r.get('chunks_created', 0)} chunks)")

    print("\nRAG index built.")


if __name__ == "__main__":
    main()
