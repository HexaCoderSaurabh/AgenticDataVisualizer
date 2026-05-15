from app.services.conversation import build_history_context, has_explicit_time_range
from app.models import ConversationTurn


def test_has_explicit_time_range_detects_keywords():
    assert has_explicit_time_range("last 7 days")
    assert has_explicit_time_range("from 2024-01-01 to 2024-01-31")
    assert has_explicit_time_range("past 24 hours")
    assert has_explicit_time_range("between 01/01/2024 and 01/10/2024")


def test_has_explicit_time_range_false_when_missing():
    assert not has_explicit_time_range("How many conversations do we have?")


def test_build_history_context_formats_turns():
    turns = [
        ConversationTurn(question="Q1", sql="SELECT 1", summary="Answer 1"),
        ConversationTurn(question="Q2", sql=None, summary=None),
    ]
    context = build_history_context(turns)
    assert "Turn 1" in context
    assert "SQL: SELECT 1" in context
    assert "Answer: Answer 1" in context