import re
import time

from loguru import logger

_PERF = "[PERF]"  # filter logs with this tag
from fastapi import HTTPException
from app import state
from app.models import QueryRequest, QueryResponse, ConversationTurn, LLMConfig
from app.dependencies.bot_rules import get_bot_rules, get_base_prompts
from app.services.summarizer import summarize_results_v3
from app.services.vanna.sql_runner import enforce_safety
from app.services.vanna.client.vanna_client import build_vanna_client
from app.services.vanna.question_builder import build_augmented_question
from app.services.vanna.sql_runner import execute_with_healing
from app.services.schema import KNOWN_TABLES
from app.services.schema import MY_SCHEMA, BUSINESS_RULES, EXAMPLE_PAIRS

_TABLE_PATTERN = re.compile(r'\b(?:FROM|JOIN)\s+(?!\()(`?(\w+)`?)', re.IGNORECASE)

_CANNOT_ANSWER_MSG = (
    "I seem to be having trouble understanding your request. Please try rephrasing your query."
)


def _extract_tables(sql: str) -> set[str]:
    return {m.group(2) for m in _TABLE_PATTERN.finditer(sql)}


def _is_unanswerable(sql: str) -> bool:
    if "NOT_ANSWERABLE" in sql.upper():
        return True
    unknown = _extract_tables(sql) - KNOWN_TABLES
    if unknown:
        logger.warning("SQL references unknown tables: {}", unknown)
        return True
    return False


def _cannot_answer_response(request: QueryRequest) -> QueryResponse:
    return QueryResponse(
        updated_conv_context=request.conversation_context,
        query_response=_CANNOT_ANSWER_MSG,
        json_for_charting=None,
    )


def get_result_from_vanna(
    request: QueryRequest,
    llm_config: LLMConfig,
    config,
) -> QueryResponse:
    client = state.DATA_MANAGER_SERVICE.get_openai_client(request.bot_id)
    timezone = request.timezone or "UTC"
    chroma_path = f"{config.chroma_path}/{config.env}/{request.bot_id}"

    if chroma_path in state.VANNA_CACHE:
        logger.info("Using cached Vanna client — skipping training")
        vn, full_schema = state.VANNA_CACHE[chroma_path]
    else:
        logger.info("Training Vanna on schema and example pairs")
        PROMPTS = get_base_prompts()
        schema_items = PROMPTS["my_schema"] if isinstance(PROMPTS["my_schema"], list) else MY_SCHEMA
        rules_items = PROMPTS["business_rules"] if isinstance(PROMPTS["business_rules"], list) else BUSINESS_RULES
        example_pairs = PROMPTS["example_pairs"] if isinstance(PROMPTS["example_pairs"], list) else EXAMPLE_PAIRS
        bot_rules = get_bot_rules(request.bot_id)
        vn = build_vanna_client(llm_config.api_key, llm_config.model_name, chroma_path)
        full_schema="\n\n".join(schema_items + rules_items + ([bot_rules] if bot_rules else []))
        for item in schema_items:
            vn.train(ddl=item)
        for item in rules_items:
            vn.train(documentation=item)
        if bot_rules:
            vn.train(documentation="\n\n## BOT-SPECIFIC RULES (override all above)\n" + bot_rules)
        for pair in example_pairs:
            vn.train(question=pair["question"], sql=pair["sql"])
        state.VANNA_CACHE[chroma_path] = (vn, full_schema)
        logger.info("Vanna client trained and cached")

    t0 = time.perf_counter()

    augmented_question, history_ctx = build_augmented_question(
        user_query=request.user_query,
        timezone=timezone,
        conversation_context=request.conversation_context,
        bot_id=request.bot_id,
        bot_reference_id=request.bot_reference_id,
        env=request.env,
        channel=request.channel,
    )
    logger.debug("{} build_augmented_question={:.2f}s", _PERF, time.perf_counter() - t0)

    logger.info("Augmented question sent to Vanna | question={}", augmented_question)
    try:
        logger.info("Generating SQL via Vanna")
        t1 = time.perf_counter()
        sql = vn.generate_sql(augmented_question)
        logger.debug("{} generate_sql={:.2f}s", _PERF, time.perf_counter() - t1)
        logger.info(f"Generated SQL: {sql}")

        if _is_unanswerable(sql):
            logger.warning("Vanna returned unanswerable response: {}", sql)
            return _cannot_answer_response(request)

        first_word = sql.strip().split()[0].upper() if sql.strip() else ""
        if first_word != "SELECT":
            logger.warning("Vanna returned non-SQL response: {}", sql)
            return _cannot_answer_response(request)

        sql = enforce_safety(sql)
    except Exception as exc:
        logger.exception("SQL generation failed")
        raise HTTPException(status_code=400, detail=str(exc))

    t2 = time.perf_counter()
    columns, rows, sql = execute_with_healing(
        client=client,
        model_name=llm_config.model_name,
        sql=sql,
        question=request.user_query,
        schema=full_schema,
        history_ctx=history_ctx,
        max_retries=config.max_retries,
        max_rows=config.max_rows,
    )
    logger.debug("{} execute_with_healing={:.2f}s", _PERF, time.perf_counter() - t2)

    logger.info("Summarizing results")
    t3 = time.perf_counter()
    summary_payload = summarize_results_v3(
        client=client,
        model=llm_config.model_name,
        question=request.user_query,
        sql=sql,
        columns=columns,
        rows=rows,
    )
    logger.debug("{} summarize_results_v3={:.2f}s", _PERF, time.perf_counter() - t3)
    summary = str(summary_payload.get("summary", ""))

    logger.debug("{} total={:.2f}s", _PERF, time.perf_counter() - t0)
    logger.info("Returning response")
    return QueryResponse(
        updated_conv_context=request.conversation_context + [
            ConversationTurn(question=request.user_query, sql=sql, summary=summary)
        ],
        query_response=summary,
        json_for_charting=summary_payload.get("json_for_charting"),
    )
