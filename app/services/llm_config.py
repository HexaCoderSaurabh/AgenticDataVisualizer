from openai import OpenAI
from loguru import logger
from app.models import LLMConfig
from app.core.http_client import BaseHttpClient
from cachetools import TTLCache


class DataManagerService:
    def __init__(self, base_url: str, secret_key: str, ttl: int = 1800):
        self.http_client = BaseHttpClient(base_url)
        self._secret_key = secret_key
        # Cache stores (LLMConfig, OpenAI) tuples so the client is recreated
        # whenever the config TTL expires (e.g. on API key rotation).
        self._cache: TTLCache = TTLCache(maxsize=128, ttl=ttl)

    def _fetch_and_cache(self, botId: str) -> tuple[LLMConfig, OpenAI]:
        logger.info("LLM config cache MISS | bot_id={} — fetching from DataManager", botId)
        response = self.http_client.request(
            "GET",
            "/generative_ai/services",
            params={
                "env": "SANDBOX",
                "serviceNames": "ANALYTICS_INSIGHT_GENERATION",
                "integrationCredentials": "true",
            },
            headers={
                "clientSecretKey": self._secret_key,
                "x-user-id": "analytics-whisperer",
                "x-bot-id": botId,
            },
        )
        llm_config = LLMConfig(**response["payload"][0])
        openai_client = OpenAI(api_key=llm_config.api_key)
        self._cache[botId] = (llm_config, openai_client)
        logger.info("LLM config fetched and cached | bot_id={} model_name={}", botId, llm_config.model_name)
        return llm_config, openai_client

    def get_llm_config(self, botId: str) -> LLMConfig:
        try:
            if botId in self._cache:
                logger.info("LLM config cache HIT | bot_id={}", botId)
                return self._cache[botId][0]
            return self._fetch_and_cache(botId)[0]
        except Exception as e:
            logger.error("Error fetching LLM config | bot_id={} error={}", botId, e)
            raise

    def get_openai_client(self, botId: str) -> OpenAI:
        try:
            if botId in self._cache:
                return self._cache[botId][1]
            return self._fetch_and_cache(botId)[1]
        except Exception as e:
            logger.error("Error getting OpenAI client | bot_id={} error={}", botId, e)
            raise

    def close(self):
        self.http_client.close()
