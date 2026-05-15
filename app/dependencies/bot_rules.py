import time
import json
from typing import Optional
from loguru import logger
from app.services.ds_service.client import _USE_CASE, _USE_CASE_BOT_RULES


def get_base_prompts() -> dict:
    """Return my_schema, business_rules, example_pairs — fetches from DS service if not yet loaded."""
    from app import state
    if not state.PROMPTS["my_schema"] and state.DS_SERVICE is not None:  # empty list is falsy
        try:
            data = state.DS_SERVICE.get_prompt(bot_id="all", use_case=_USE_CASE)
            raw = data.get("prompt") or (data.get("data") or {}).get("prompt") or "{}"
            parsed = json.loads(raw)
            state.PROMPTS["my_schema"] = parsed.get("my_schema", [])
            state.PROMPTS["business_rules"] = parsed.get("business_rules", "")
            state.PROMPTS["example_pairs"] = parsed.get("example_pairs", [])
            logger.info("Base prompts loaded from DS service")
        except Exception as exc:
            logger.warning("Failed to load base prompts | error={}", exc)
    return state.PROMPTS


def get_bot_rules(bot_id: str) -> Optional[str]:
    get_base_prompts()

    from app import state
    entry = state.PROMPTS["bot_rules"].get(bot_id)
    if entry and entry["expires_at"] > time.time():
        return entry["rules"]

    # TTL miss — fetch from DS service and repopulate cache.
    if state.DS_SERVICE is None:
        return None
    try:
        data = state.DS_SERVICE.get_prompt(bot_id=bot_id, use_case=_USE_CASE_BOT_RULES)
        rules: str = data.get("prompt") or (data.get("data") or {}).get("prompt") or ""
        if rules:
            state.PROMPTS["bot_rules"][bot_id] = {
                "rules": rules,
                "expires_at": time.time() + state.BOT_RULES_TTL,
            }
        return rules or None
    except Exception as exc:
        logger.warning("Failed to fetch bot rules | bot_id={} error={}", bot_id, exc)
        return None
