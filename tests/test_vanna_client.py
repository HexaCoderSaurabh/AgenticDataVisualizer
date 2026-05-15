from app.services.vanna_client import build_vanna_client


def test_build_vanna_client_sets_config(monkeypatch):
    class DummyChatbot:
        def __init__(self, config=None):
            self.config = config

    monkeypatch.setattr("app.services.vanna_client.MySQLChatbot", DummyChatbot)
    client = build_vanna_client("key", "model", "/tmp/chroma")
    assert client.config["api_key"] == "key"
    assert client.config["model"] == "model"
    assert client.config["path"] == "/tmp/chroma"