import json
import time
from typing import Dict, List
from openai import OpenAI
from app.prompts_constant import SUMMARIZE_SYSTEM
from .charting import generate_charts
from concurrent.futures import ThreadPoolExecutor
from loguru import logger

def summarize_results_opensearch(
    client: OpenAI,
    model: str,
    question: str,
    dsl: dict,
    opensearch_response: dict,
) -> Dict[str, object]:
    hits = opensearch_response.get("hits", {})
    total = hits.get("total", {}).get("value", 0)
    documents = hits.get("hits", [])
    aggregations = opensearch_response.get("aggregations", {})

    if aggregations:
        results_str = f"Aggregation results:\n{json.dumps(aggregations, indent=2)}"
    elif documents:
        sources = [doc.get("_source", {}) for doc in documents]
        results_str = f"Top {len(sources)} of {total} conversations:\n{json.dumps(sources, indent=2)}"
    else:
        results_str = "No results found."

    summary_prompt = f"""
        User question: "{question}"

        OpenSearch DSL executed:
        {json.dumps(dsl, indent=2)}

        Results:
        {results_str}
        (Total matching conversations: {total})
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SUMMARIZE_SYSTEM},
            {"role": "user", "content": summary_prompt},
        ],
        temperature=0.0,
    )

    raw = response.choices[0].message.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"summary": raw}


def summarize_results(
    client: OpenAI,
    model: str,
    question: str,
    sql: str,
    columns: List[str],
    rows: List[tuple],
) -> Dict[str, object]:
    # Build a tabular string to ground the LLM summary + chart config.
    if rows:
        header = " | ".join(columns)
        divider = "-" * len(header)
        lines = [header, divider] + [" | ".join(str(v) for v in row) for row in rows]
        results_str = "\n".join(lines)
        count_str = f"({len(rows)} row{'s' if len(rows) != 1 else ''} returned)"
    else:
        results_str = "No rows returned."
        count_str = ""

    summary_prompt = f"""
You are a data analyst. A user asked a question, a SQL query was run, and results were returned.
Your job is to:
1. Summarize the results in plain English for a non-technical user.
2. Recommend the most appropriate chart type for the data.
3. Generate the corresponding Highcharts JS configuration object.

User question: "{question}"

SQL executed:
{sql}

Results:
{results_str}
{count_str}

## CHART SELECTION RULES
Choose the chart type based on the data shape:
- TIME SERIES     → Use 'line' chart when data has a date/datetime column + one or more numeric columns.
- COMPARISON      → Use 'bar' or 'column' chart when comparing categories against a numeric value.
- DISTRIBUTION    → Use 'pie' chart when data has 2 columns: a category and a single numeric value representing parts of a whole.
- RANKING         → Use 'bar' chart (horizontal) when showing top N items ranked by a metric.
- TREND + COMPARE → Use 'line' with multiple series when comparing trends of multiple categories over time.
- SINGLE VALUE    → Set chart_type to 'none' if result is a single scalar value (e.g. total count, one percentage). No chart needed.
- NO DATA         → Set chart_type to 'none' if no rows were returned.

## OUTPUT FORMAT
Respond ONLY with a valid JSON object, no markdown, no explanation, no backticks. Use this exact structure:

{{
  "summary": "Plain English summary of the results here.",
  "chart_type": "line | column | bar | pie | none",
  "chart_reasoning": "One sentence explaining why this chart type was chosen.",
  "highcharts_config": {{
    "chart": {{ "type": "column" }},
    "title": {{ "text": "Chart title here" }},
    "xAxis": {{ "categories": ["cat1", "cat2"], "title": {{ "text": "X axis label" }} }},
    "yAxis": {{ "title": {{ "text": "Y axis label" }} }},
    "series": [
      {{ "name": "Series name", "data": [1, 2, 3] }}
    ],
    "tooltip": {{ "shared": true }},
    "legend": {{ "enabled": true }},
    "credits": {{ "enabled": false }}
  }}
}}

For 'pie' charts use this series format instead:
"series": [{{ "name": "Category", "data": [{{ "name": "label", "y": value }}, ...] }}]

For 'line' charts with dates use this xAxis format instead:
"xAxis": {{ "type": "datetime", "title": {{ "text": "Date" }} }}
And use timestamp milliseconds in series data: [timestamp_ms, value]

If chart_type is 'none', set highcharts_config to null.
"""

    # Ask the LLM for summary + Highcharts configuration in JSON.
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": summary_prompt}],
        temperature=0.1,
    )

    raw = response.choices[0].message.content.strip()

    # Strip code fences to maximize JSON parse success.
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "summary": raw,
            "chart_type": "none",
            "chart_reasoning": "Could not parse structured response.",
            "highcharts_config": None,
        }



def summarize_results_v2(
    client: OpenAI,
    model: str,
    question: str,
    sql: str,
    columns: List[str],
    rows: List[tuple],
) -> Dict[str, object]:
    # Build a tabular string to ground the LLM summary.
    if rows:
        header = " | ".join(columns)
        divider = "-" * len(header)
        lines = [header, divider] + [" | ".join(str(v) for v in row) for row in rows]
        results_str = "\n".join(lines)
        count_str = f"({len(rows)} row{'s' if len(rows) != 1 else ''} returned)"
    else:
        results_str = "No rows returned."
        count_str = ""

    summary_prompt = f"""
You are a data analyst. A user asked a question, a SQL query was run, and results were returned.
Your job is to summarize the results as an HTML snippet for display in a web page.
Use bullet points (<ul><li>) wherever possible — for key findings, notable values, comparisons, trends, or any list of items.
Keep your response concise — avoid unnecessary elaboration or repetition.
CRITICAL: If you refer to the analytics system or assistant by name, call it "Agent" — never use the word "bot".
CRITICAL: Focus ONLY on the metric values that answer the user question. Do NOT mention or repeat filter/dimension columns from the data (such as environment, channel, language, scope, or any column that looks like a filter or configuration value). If the result has only one row with filter columns and one metric, just state the metric plainly.

User question: "{question}"

SQL executed:
{sql}

Results:
{results_str}
{count_str}

## OUTPUT FORMAT
Respond ONLY with a valid JSON object, no markdown, no explanation, no backticks. Use this exact structure:

{{
  "summary": "<p>Concise HTML summary of the results here. Use <strong>, <ul>, <table>, etc. as appropriate. Use bullet points (<ul><li>) wherever possible to present key findings, highlights, or lists of values.</p>"
}}
"""

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": summary_prompt}],
        temperature=0.1,
    )

    raw = response.choices[0].message.content.strip()

    # Strip code fences to maximize JSON parse success.
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"summary": raw}


def summarize_results_v3(
    client: OpenAI,
    model: str,
    question: str,
    sql: str,
    columns: List[str],
    rows: List[tuple],
) -> Dict[str, object]:
    # Build a tabular string to ground the LLM summary.
    if rows:
        header = " | ".join(columns)
        divider = "-" * len(header)
        lines = [header, divider] + [" | ".join(str(v) for v in row) for row in rows]
        results_str = "\n".join(lines)
        count_str = f"({len(rows)} row{'s' if len(rows) != 1 else ''} returned)"
    else:
        results_str = "No rows returned."
        count_str = ""

    summary_prompt = f"""
        User question: "{question}"

        SQL executed:
        {sql}

        Results:
        {results_str}
        {count_str}
    """

    _t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        future_summary = pool.submit(
            client.chat.completions.create,
            model=model,
            messages=[
                {"role": "system", "content": SUMMARIZE_SYSTEM},
                {"role": "user", "content": summary_prompt},
            ],
            temperature=0.0,
        )
        future_chart_config = pool.submit(
            generate_charts,
            client=client,
            model=model,
            question=question,
            data=results_str
        )
        future_summary.add_done_callback(lambda _: logger.debug("[PERF] summary_llm_call={:.2f}s", time.perf_counter() - _t0))
        future_chart_config.add_done_callback(lambda _: logger.debug("[PERF] chart_llm_call={:.2f}s", time.perf_counter() - _t0))

    response = future_summary.result()
    chart_config = future_chart_config.result()

    raw = response.choices[0].message.content.strip()

    # Strip code fences to maximize JSON parse success.
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        processed_data = json.loads(raw)
    except json.JSONDecodeError:
        processed_data = {"summary": raw}

    try:
        parsed_chart = json.loads(chart_config)
        if parsed_chart.get("no_chart"):
            processed_data["json_for_charting"] = None
        else:
            processed_data["json_for_charting"] = parsed_chart
    except json.JSONDecodeError:
        logger.warning("Failed to parse chart_config as JSON, skipping chart")
        processed_data["json_for_charting"] = None

    return processed_data
