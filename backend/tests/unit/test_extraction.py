"""Feature tests: AI needs extraction fallback (no paid LLM)."""
from app.ai.extraction import _fallback_extraction


def test_fallback_extracts_english_blankets():
    result = _fallback_extraction("We need 10 blankets for adults urgently.")
    assert result["status"] == "PENDING_CONFIRMATION"
    cats = [i["category"] for i in result["items"]]
    assert "blanket" in cats
    blanket = next(i for i in result["items"] if i["category"] == "blanket")
    assert blanket["quantity"] == 10


def test_fallback_extracts_hindi_hinglish():
    result = _fallback_extraction(
        "Bhai, 5 bachon ke liye jackets chahiye aur 3 elderly logon ke liye blankets."
    )
    cats = {i["category"] for i in result["items"]}
    assert "jacket" in cats
    assert "blanket" in cats


def test_fallback_extracts_socks_and_gloves():
    result = _fallback_extraction("Need 12 gloves and 12 caps for all ages.")
    cats = {i["category"] for i in result["items"]}
    assert "gloves" in cats
    assert "winter_cap" in cats


def test_fallback_marks_missing_size_for_jacket():
    result = _fallback_extraction("Need 4 jackets")
    assert any("size" in m for m in result["missing_fields"])


def test_fallback_blanket_does_not_require_size():
    result = _fallback_extraction("Need 8 blankets")
    size_missing = [m for m in result["missing_fields"] if "size" in m]
    assert size_missing == []


def test_fallback_empty_text():
    result = _fallback_extraction("hello world nothing useful")
    assert result["items"] == []
    assert result["original_text"] == "hello world nothing useful"
