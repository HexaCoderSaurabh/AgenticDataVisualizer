import json
from app.services.summarizer import summarize_results
from tests.conftest import DummyOpenAI


def test_summarizer_parses_json_payload():
    payload = {
        "summary": "All good",
        "chart_type": "line",
        "chart_reasoning": "Time series",
        "highcharts_config": {"chart": {"type": "line"}},
    }
    client = DummyOpenAI(json.dumps(payload))
    result = summarize_results(
        client=client,
        model="gpt-5.4",
        question="Test",
        sql="SELECT 1",
        columns=["value"],
        rows=[(1,)],
    )
    assert result["summary"] == "All good"
    assert result["chart_type"] == "line"
    assert result["highcharts_config"]["chart"]["type"] == "line"


def test_summarizer_fallback_on_invalid_json():
    client = DummyOpenAI("not json")
    result = summarize_results(
        client=client,
        model="gpt-5.4",
        question="Test",
        sql="SELECT 1",
        columns=["value"],
        rows=[(1,)],
    )
    assert result["chart_type"] == "none"
    assert result["highcharts_config"] is None