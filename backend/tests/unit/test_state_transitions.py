"""Unit tests for assignment state transitions."""
import pytest
from app.repositories.assignments import VALID_TRANSITIONS


def test_open_can_be_claimed():
    assert "claimed" in VALID_TRANSITIONS["open"]


def test_open_can_be_cancelled():
    assert "cancelled" in VALID_TRANSITIONS["open"]


def test_claimed_can_be_picked_up():
    assert "picked_up" in VALID_TRANSITIONS["claimed"]


def test_claimed_can_be_cancelled():
    assert "cancelled" in VALID_TRANSITIONS["claimed"]


def test_picked_up_can_be_delivered():
    assert "delivered" in VALID_TRANSITIONS["picked_up"]


def test_delivered_can_be_confirmed():
    assert "receipt_confirmed" in VALID_TRANSITIONS["delivered"]


def test_open_cannot_be_delivered():
    assert "delivered" not in VALID_TRANSITIONS["open"]


def test_picked_up_cannot_be_cancelled():
    assert "cancelled" not in VALID_TRANSITIONS.get("picked_up", set())
