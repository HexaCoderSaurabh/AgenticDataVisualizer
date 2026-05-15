import re
from typing import List
from app.models import ConversationTurn


HISTORY_WINDOW = 5

_TIME_RANGE_REGEX = re.compile(
    r"("  # start
    r"\b(last|past|previous|next|since|between|from|to)\b"
    r"|\b(today|yesterday|tomorrow|week|month|year|quarter|q[1-4])\b"
    r"|\b\d+\s?(minute|hour|day|week|month|year)s?\b"
    r"|\b\d{4}-\d{2}-\d{2}\b"
    r"|\b\d{1,2}/\d{1,2}/\d{2,4}\b"
    r")",
    re.IGNORECASE,
)


def build_history_context(conversation_context: List[ConversationTurn]) -> str:
    # Format recent turns to provide conversational continuity for follow-ups.
    if not conversation_context:
        return ""
    recent = conversation_context[-HISTORY_WINDOW:]
    lines = ["\n## RECENT CONVERSATION CONTEXT (for follow-up questions)"]
    for i, turn in enumerate(recent, 1):
        lines.append(f"Turn {i}:")
        lines.append(f"  Q: {turn.question}")
        if turn.sql:
            lines.append(f"  SQL: {turn.sql}")
        if turn.summary:
            lines.append(f"  Answer: {turn.summary[:200]}...")
    return "\n".join(lines)


def has_explicit_time_range(text: str) -> bool:
    # Detect explicit time ranges to avoid overriding user-specified windows.
    if not text:
        return False
    return bool(_TIME_RANGE_REGEX.search(text))
