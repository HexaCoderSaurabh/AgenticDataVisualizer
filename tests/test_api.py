from fastapi.testclient import TestClient

import app.state as state
from app.main import create_app
from tests.conftest import DummyConfig, DummyOpenAI


def test_query_endpoint_uses_startup_config(monkeypatch):
    dummy_config = DummyConfig()
    state.CONFIG = dummy_config

    class DummyVanna:
        def train(self, **_):
            return None

        def connect_to_mysql(self, **_):
            return None

        def generate_sql(self, _):
            return "SELECT 1 AS value"

    monkeypatch.setattr("app.api.build_vanna_client", lambda *_, **__: DummyVanna())
    monkeypatch.setattr("app.api.OpenAI", lambda **_: DummyOpenAI("{}"))
    class DummyConn:
        def close(self):
            return None

    monkeypatch.setattr("app.api.create_mysql_connection", lambda **_: DummyConn())
    monkeypatch.setattr("app.api.run_safe_query", lambda *_: (["value"], [(1,)]))
    monkeypatch.setattr("app.api.summarize_results", lambda **_: {
        "summary": "ok",
        "chart_type": "none",
        "chart_reasoning": "scalar",
        "highcharts_config": None,
    })
    monkeypatch.setattr("app.api.enforce_safety", lambda sql: sql)

    app = create_app()
    client = TestClient(app)

    payload = {
        "bot_id": "bot",
        "bot_reference_id": "botref",
        "channel": "NCW",
        "user_query": "How many conversations?",
        "conversation_context": [],
    }
    response = client.post("/query", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["query_response"] == "ok"
    assert data["json_for_charting"]["table"]["columns"] == ["value"]
    assert data["json_for_charting"]["table"]["rows"] == [[1]]