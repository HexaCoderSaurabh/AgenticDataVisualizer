import os
import sys
import types
from dataclasses import dataclass

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


@dataclass
class DummyConfig:
    env: str = "dev"
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "user"
    mysql_password: str = "pass"
    mysql_database: str = "db"
    openai_api_key: str = "test-key"
    openai_model: str = "gpt-5.4"
    chroma_path: str = "/tmp/chroma"
    max_rows: int = 50
    max_retries: int = 1
    json_logging: bool = True


class DummyOpenAIResponse:
    def __init__(self, content: str):
        self.choices = [types.SimpleNamespace(message=types.SimpleNamespace(content=content))]


class DummyOpenAI:
    def __init__(self, response_content: str):
        self._response_content = response_content
        self.chat = types.SimpleNamespace(
            completions=types.SimpleNamespace(
                create=lambda **_: DummyOpenAIResponse(self._response_content)
            )
        )
