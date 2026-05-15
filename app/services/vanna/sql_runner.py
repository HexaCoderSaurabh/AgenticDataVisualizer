from typing import List, Tuple
from openai import OpenAI
from loguru import logger
from fastapi import HTTPException
from app.services.sql_engine import get_connection, run_safe_query, enforce_safety


def self_healing_sql(
    client: OpenAI,
    model: str,
    question: str,
    failed_sql: str,
    error: str,
    schema: str,
    history_ctx: str,
) -> str:
    fix_prompt = f"""
You are a MySQL expert. The following SQL query failed.

Original question: {question}
Failed SQL:
{failed_sql}

Error message:
{error}

Database schema:
{schema}

{history_ctx}

Return ONLY the corrected SQL query with no explanation, no markdown, no backticks.
"""
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": fix_prompt}],
        temperature=0
    )
    return response.choices[0].message.content.strip()


def execute_with_healing(
    client: OpenAI,
    model_name: str,
    sql: str,
    question: str,
    schema: str,
    history_ctx: str,
    max_retries: int,
    max_rows: int,
) -> Tuple[List[str], List[tuple], str]:
    """Execute SQL against MySQL with self-healing retries. Returns (columns, rows, final_sql)."""
    columns: List[str] = []
    rows: List[tuple] = []

    logger.info("Getting MySQL connection from pool")
    conn = get_connection()
    try:
        for attempt in range(1 + max_retries):
            try:
                logger.info("Executing SQL")
                columns, rows = run_safe_query(conn, sql, max_rows)
                break
            except Exception as exc:
                last_error = str(exc)
                if attempt < max_retries:
                    logger.warning("SQL failed, attempting self-healing")
                    sql = self_healing_sql(
                        client=client,
                        model=model_name,
                        question=question,
                        failed_sql=sql,
                        error=last_error,
                        schema=schema,
                        history_ctx=history_ctx,
                    )
                    sql = enforce_safety(sql)
                    logger.info(f"Healed SQL: {sql}")
                else:
                    raise HTTPException(status_code=500, detail=last_error)
    finally:
        conn.close()

    return columns, rows, sql
