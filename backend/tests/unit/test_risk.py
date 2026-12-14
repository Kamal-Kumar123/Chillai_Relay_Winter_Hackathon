"""Unit tests for risk scoring."""
import pytest
from app.services.risk import calculate_priority_score, assess_vulnerability, assess_deadline_urgency, assess_shortage_severity


def test_priority_score_basic():
    result = calculate_priority_score(50, 50, 50, 50)
    assert result["priority_score"] == 50.0


def test_priority_score_zero():
    result = calculate_priority_score(0, 0, 0, 0)
    assert result["priority_score"] == 0.0


def test_priority_score_max():
    result = calculate_priority_score(100, 100, 100, 100)
    assert result["priority_score"] == 100.0


def test_vulnerability_elderly():
    score = assess_vulnerability("elderly")
    assert score > assess_vulnerability("adult")


def test_vulnerability_child():
    score = assess_vulnerability("child")
    assert score > assess_vulnerability("adult")


def test_deadline_urgency_none():
    score = assess_deadline_urgency(None)
    assert score == 30.0


def test_shortage_zero_available():
    score = assess_shortage_severity(10, 0)
    assert score == 100.0


def test_shortage_fully_met():
    score = assess_shortage_severity(10, 20)
    assert score == 10.0
