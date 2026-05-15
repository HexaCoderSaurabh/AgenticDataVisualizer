import re
from typing import List, Tuple
from app.models import ConversationTurn


_HISTORY_WINDOW = 5

_TIME_RANGE_REGEX = re.compile(
    r"("
    r"\b(last|past|previous|next|since|between|from|to)\b"
    r"|\b(today|yesterday|tomorrow|week|month|year|quarter|q[1-4])\b"
    r"|\b\d+\s?(minute|hour|day|week|month|year)s?\b"
    r"|\b\d{4}-\d{2}-\d{2}\b"
    r"|\b\d{1,2}/\d{1,2}/\d{2,4}\b"
    r")",
    re.IGNORECASE,
)


def build_history_context(conversation_context: List[ConversationTurn]) -> str:
    if not conversation_context:
        return ""
    recent = conversation_context[-_HISTORY_WINDOW:]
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
    if not text:
        return False
    return bool(_TIME_RANGE_REGEX.search(text))


def build_augmented_question(
    user_query: str,
    timezone: str,
    conversation_context: List[ConversationTurn],
    bot_id: str = "",
    bot_reference_id: str = "",
    env: str = "",
    channel: str = "",
) -> Tuple[str, str]:
    """Returns (augmented_question, history_ctx)."""
    history_ctx = build_history_context(conversation_context)
    augmented = user_query
    if history_ctx:
        augmented = f"{history_ctx}\n\nNew question (may reference the above): {user_query}"
    context_line = (
        f"[Query context — use these exact values in WHERE clauses: "
        f"botId={bot_id}, botReferenceId={bot_reference_id}, "
        f"env={env}, channel={channel}, timezone={timezone}]"
    )
    augmented = f"{context_line} {augmented}"
    if not has_explicit_time_range(user_query):
        augmented = (
            f"If the user did not specify a time range, default to the last 7 days using "
            f"DATE(CONVERT_TZ(NOW(), 'UTC', '{timezone}')) as today. {augmented}"
        )
    return augmented, history_ctx
