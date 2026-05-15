from typing import Optional
from app.config import AppConfig

CONFIG: Optional[AppConfig] = None

# Cache of trained Vanna instances keyed by chroma_path (env/bot_reference_id/channel).
# Training is skipped on subsequent requests for the same bot/channel.
VANNA_CACHE: dict = {}

SESSION_STORE: dict[str, list] = {}

# MySQL connection pool — initialized once at startup, reused across requests.
DB_POOL = None

# DataManager service — initialized at startup, reused across requests.
DATA_MANAGER_SERVICE = None

OPENSEARCH_CLIENT = None

DS_SERVICE = None

# my_schema, business_rules, example_pairs — loaded once from DS service, no TTL.
# bot_rules — per-bot TTL cache: { bot_id: { "rules": str, "expires_at": float } }
BOT_RULES_TTL: int = 300  # seconds

PROMPTS: dict = {
    "my_schema": [],
    "business_rules": "",
    "example_pairs": [],
    "bot_rules": {},
}