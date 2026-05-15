from loguru import logger
from app.core.http_client import BaseHttpClient

_USE_CASE = "generative_ai:ANALYTICS_INSIGHT_GENERATION:SQL_GENERATION"
_USE_CASE_BOT_RULES = "generative_ai:ANALYTICS_INSIGHT_GENERATION:SQL_GENERATION_BOT_RULES"
_MODEL_TYPE = "ANALYTICS_INSIGHT_GENERATION_V1"
_CAPABILITY = "ANALYTICS_INSIGHT_GENERATION"
_CAPABILITY_TASK = "SQL_GENERATION"


_USER_ID = "analytics-whisperer"


class DSService:
    def __init__(self, base_url: str, api_key: str):
        self.http_client = BaseHttpClient(base_url)
        self._api_key = api_key

    def _headers(self, bot_id: str, bot_ref_id: str = "") -> dict:
        headers = {
            "x-bot-id": bot_id,
            "serviceEndpointType": "LAMBDA",
            "x-api-key": self._api_key,
            "x-user-id": _USER_ID,
        }
        if bot_ref_id:
            headers["x-bot-ref-id"] = bot_ref_id
        return headers

    def create_prompt(
        self,
        bot_id: str,
        prompt: str,
        bot_ref_id: str = "",
        mode: str = "SANDBOX",
        use_case: str = _USE_CASE,
    ) -> dict:
        logger.info("Creating prompt | bot_id={} mode={} use_case={}", bot_id, mode, use_case)
        return self.http_client.request(
            "POST",
            f"/ds/languagemodel/prompts?useCase={use_case}",
            json={
                "prompt": prompt,
                "useCase": use_case,
                "modelType": _MODEL_TYPE,
                "capability": _CAPABILITY,
                "capabilityTask": _CAPABILITY_TASK,
                "mode": mode,
            },
            headers=self._headers(bot_id, bot_ref_id),
        )

    def get_prompt_with_id(self, bot_id: str, prompt_id: str, use_case: str = _USE_CASE) -> dict:
        logger.info("Fetching prompt | bot_id={} prompt_id={} use_case={}", bot_id, prompt_id, use_case)
        return self.http_client.request(
            "GET",
            f"/ds/languagemodel/prompts/{prompt_id}?useCase={use_case}",
            headers=self._headers(bot_id),
        )

    def get_prompt(self, bot_id: str, use_case: str = _USE_CASE, mode: str = "SANDBOX") -> dict:
        logger.info("Fetching latest prompt | bot_id={} use_case={}", bot_id, use_case)
        return self.http_client.request(
            "GET",
            f"/ds/languagemodel/prompts?modelType={_MODEL_TYPE}&capability={_CAPABILITY}&capabilityTask={_CAPABILITY_TASK}&useCase={use_case}&mode={mode}",
            headers=self._headers(bot_id),
        )

    def close(self):
        self.http_client.close()
