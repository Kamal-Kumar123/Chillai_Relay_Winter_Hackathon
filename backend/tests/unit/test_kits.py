"""Feature tests: winter kit templates and feasibility math."""
from app.services.kits import KIT_TEMPLATES, get_templates, calculate_feasibility


def test_four_kit_templates_exist():
    templates = get_templates()
    assert len(templates) == 4
    ids = {t["template_id"] for t in templates}
    assert ids == {"adult_standard", "child_standard", "elderly_standard", "full_adult"}


def test_adult_kit_has_three_items():
    adult = KIT_TEMPLATES["adult_standard"]
    cats = [i["category"] for i in adult["items"]]
    assert cats == ["blanket", "jacket", "socks"]


def test_feasibility_unknown_template():
    result = calculate_feasibility(template_id="does_not_exist")
    assert result["total_kits_possible"] == 0
    assert result["feasibility"] == []


def test_feasibility_with_mock_inventory(monkeypatch):
    """Bottleneck = min(available / needed_per_kit) across categories."""
    fake_inv = [
        {"category": "blanket", "available_quantity": 10, "beneficiary_group": "any", "size": "one_size"},
        {"category": "jacket", "available_quantity": 4, "beneficiary_group": "adult", "size": "m"},
        {"category": "socks", "available_quantity": 20, "beneficiary_group": "any", "size": "one_size"},
    ]
    monkeypatch.setattr(
        "app.services.kits.inventory_repo.get_available_inventory",
        lambda: fake_inv,
    )
    result = calculate_feasibility(template_id="adult_standard", beneficiary_group="adult")
    # jackets limit to 4 kits
    assert result["total_kits_possible"] == 4
    row = result["feasibility"][0]
    assert row["max_complete_kits"] == 4
    assert row["limiting_item"] == "jacket"
