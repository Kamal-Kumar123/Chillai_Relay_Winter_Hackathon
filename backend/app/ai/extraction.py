"""AI-powered multilingual needs extraction."""
from __future__ import annotations

from typing import Any, Dict

from app.ai.factory import get_llm_provider
from app.ai.prompts import EXTRACTION_SYSTEM_PROMPT, EXTRACTION_USER_TEMPLATE
from app.ai.schemas import ExtractionResultSchema
from app.core.logging import logger


async def extract_relief_needs(text: str) -> Dict[str, Any]:
    provider = get_llm_provider()
    prompt = EXTRACTION_USER_TEMPLATE.format(text=text)

    response = await provider.extract_structured(
        prompt=prompt,
        schema=ExtractionResultSchema,
        system=EXTRACTION_SYSTEM_PROMPT,
        temperature=0.1,
    )

    if response.success and response.structured:
        result = response.structured
        result["original_text"] = text
        result["status"] = "PENDING_CONFIRMATION"

        # Accessories / blankets: default one_size so missing size is not a false skip
        _ONE_SIZE = {"blanket", "socks", "winter_cap", "gloves"}
        for item in result.get("items", []):
            if item.get("category") in _ONE_SIZE and not item.get("size"):
                item["size"] = "one_size"

        missing: list = []
        for i, item in enumerate(result.get("items", [])):
            if not item.get("quantity"):
                missing.append(f"items[{i}].quantity")
            cat = item.get("category")
            if not item.get("size") and cat not in _ONE_SIZE:
                missing.append(f"items[{i}].size")
            if not cat:
                missing.append(f"items[{i}].category")
        for field in result.get("missing_fields") or []:
            if field.endswith(".size"):
                continue  # rebuild size warnings above
            if field not in missing:
                missing.append(field)
        result["missing_fields"] = missing
        result["extraction_mode"] = "ai"
        result["provider"] = response.provider or "unknown"

        return result

    logger.warning(f"AI extraction failed: {response.error}")
    fallback = _fallback_extraction(text)
    fallback["extraction_mode"] = "fallback"
    fallback["provider"] = "keyword"
    fallback["ai_error"] = response.error
    return fallback


def _fallback_extraction(text: str) -> Dict[str, Any]:
    text_lower = text.lower()
    items = []

    category_keywords = {
        "blanket": ["blanket", "kambal", "razai", "quilt"],
        "jacket": ["jacket", "jaket", "coat"],
        "socks": ["socks", "moze", "jurab"],
        "winter_shoes": ["shoes", "joote", "boot"],
        "sweater": ["sweater", "sweter"],
        "gloves": ["gloves", "dastane", "glove"],
        "winter_cap": ["cap", "topi", "hat"],
    }

    group_keywords = {
        "child": ["bachon", "bachche", "bachchon", "children", "kids", "child", "bacchon"],
        "elderly": ["buzurg", "elderly", "old", "bade", "budhon"],
        "adult": ["adult", "logon", "log", "aadmi", "people"],
    }

    import re
    numbers = re.findall(r'\d+', text)

    for category, keywords in category_keywords.items():
        for kw in keywords:
            if kw in text_lower:
                qty = None
                for num_match in re.finditer(r'(\d+)\s*(?:\w+\s+)?' + re.escape(kw), text_lower):
                    qty = int(num_match.group(1))
                    break
                if qty is None:
                    pos = text_lower.find(kw)
                    before = text_lower[:pos]
                    nums = re.findall(r'\d+', before[-20:])
                    if nums:
                        qty = int(nums[-1])

                group = "any"
                for grp, grp_kws in group_keywords.items():
                    if any(gk in text_lower for gk in grp_kws):
                        group = grp
                        break

                items.append({
                    "category": category,
                    "quantity": qty,
                    "beneficiary_group": group,
                    "size": None,
                })
                break

    _ONE_SIZE = {"blanket", "socks", "winter_cap", "gloves"}
    for item in items:
        if item.get("category") in _ONE_SIZE and not item.get("size"):
            item["size"] = "one_size"

    missing = []
    for i, item in enumerate(items):
        if not item.get("quantity"):
            missing.append(f"items[{i}].quantity")
        if not item.get("size") and item.get("category") not in _ONE_SIZE:
            missing.append(f"items[{i}].size")

    return {
        "items": items,
        "deadline_text": None,
        "deadline_iso": None,
        "destination": None,
        "missing_fields": missing,
        "notes": "Extracted using fallback keyword matching (AI unavailable)",
        "original_text": text,
        "status": "PENDING_CONFIRMATION",
    }
