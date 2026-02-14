"""Tests for data models."""

import pytest
from meetwise.core.models import (
    MeetingIntelligence,
    Decision,
    ActionItem,
    Blocker,
    OpenQuestion,
)


def test_decision_creation():
    """Test Decision model creation."""
    decision = Decision(
        id="dec_001",
        decision="Use microservices",
        confidence=0.9,
    )
    assert decision.id == "dec_001"
    assert decision.confidence == 0.9
    assert decision.mentioned_by == "Unknown"


def test_action_item_creation():
    """Test ActionItem model creation."""
    action = ActionItem(
        id="act_001",
        action="Write RFC",
        owner="Mike",
        confidence=0.85,
        priority="high",
    )
    assert action.owner == "Mike"
    assert action.priority == "high"


def test_meeting_intelligence_summary():
    """Test summary computation."""
    result = MeetingIntelligence(
        decisions=[
            Decision(id="d1", decision="Test", confidence=0.9),
            Decision(id="d2", decision="Test2", confidence=0.5),
        ],
        action_items=[
            ActionItem(id="a1", action="Do thing", confidence=0.8),
        ],
        blockers=[
            Blocker(id="b1", blocker="Blocked", confidence=0.3),
        ],
    )
    
    result.compute_summary()
    
    assert result.summary.total_decisions == 2
    assert result.summary.total_actions == 1
    assert result.summary.total_blockers == 1
    assert result.summary.high_confidence_count == 2  # d1 and a1
    assert result.summary.needs_review_count == 2  # d2 and b1


def test_confidence_validation():
    """Test confidence score validation."""
    with pytest.raises(ValueError):
        Decision(id="d1", decision="Test", confidence=1.5)
    
    with pytest.raises(ValueError):
        Decision(id="d1", decision="Test", confidence=-0.1)
