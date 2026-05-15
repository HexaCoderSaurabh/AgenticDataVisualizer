import httpx
from typing import Optional, Any
from loguru import logger


class BaseHttpClient:
    def __init__(self, base_url: str):
        logger.info("Initializing BaseHttpClient | base_url={}", base_url)
        self.client = httpx.Client(
            base_url=base_url,
            timeout=10.0,
            headers={"User-Agent": "analytics-whisperer"},
        )

    def request(
        self,
        method: str,
        endPoint: str,
        *,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
        headers: Optional[dict] = None,
    ) -> Any:
        logger.info("HTTP {} {} | params={} | url={}", method, endPoint, params, self.client.base_url)
        try:
            response = self.client.request(
                method, endPoint, params=params, json=json, headers=headers
            )
            response.raise_for_status()
            logger.info("HTTP {} {} | status={} | response={}", method, endPoint, response.status_code, response.json())
            return response.json()
        except httpx.HTTPError as exc:
            logger.error("HTTP {} {} failed | error={}", method, endPoint, exc)
            raise

    def close(self):
        self.client.close()
