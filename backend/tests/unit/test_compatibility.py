"""Unit tests for item compatibility."""
import pytest
from app.optimisation.compatibility import check_compatibility


def test_matching_category():
    inv = {"category": "blanket", "beneficiary_group": "any", "size": "one_size", "condition": "new", "available_quantity": 10}
    req = {"category": "blanket", "beneficiary_group": "any"}
    assert check_compatibility(inv, req) is True


def test_mismatched_category():
    inv = {"category": "jacket", "beneficiary_group": "any", "size": "one_size", "condition": "new", "available_quantity": 10}
    req = {"category": "blanket", "beneficiary_group": "any"}
    assert check_compatibility(inv, req) is False


def test_damaged_rejected():
    inv = {"category": "blanket", "beneficiary_group": "any", "size": "one_size", "condition": "damaged", "available_quantity": 10}
    req = {"category": "blanket", "beneficiary_group": "any"}
    assert check_compatibility(inv, req) is False


def test_child_adult_mismatch():
    inv = {"category": "jacket", "beneficiary_group": "adult", "size": "l", "condition": "new", "available_quantity": 10}
    req = {"category": "jacket", "beneficiary_group": "child"}
    assert check_compatibility(inv, req) is False


def test_any_group_matches():
    inv = {"category": "socks", "beneficiary_group": "any", "size": "one_size", "condition": "new", "available_quantity": 10}
    req = {"category": "socks", "beneficiary_group": "child"}
    assert check_compatibility(inv, req) is True


def test_zero_available():
    inv = {"category": "blanket", "beneficiary_group": "any", "size": "one_size", "condition": "new", "available_quantity": 0}
    req = {"category": "blanket", "beneficiary_group": "any"}
    assert check_compatibility(inv, req) is False


def test_blanket_no_size_check():
    inv = {"category": "blanket", "beneficiary_group": "any", "size": "one_size", "condition": "new", "available_quantity": 5}
    req = {"category": "blanket", "beneficiary_group": "elderly", "size": "xl"}
    assert check_compatibility(inv, req) is True
