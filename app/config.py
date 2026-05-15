import os
from dataclasses import dataclass

import httpx
from loguru import logger


@dataclass
class AppConfig:
    env: str
    mysql_host: str
    mysql_port: int
    mysql_user: str
    mysql_password: str
    mysql_database: str
    chroma_path: str
    data_service_host: str
    data_service_secret_key: str
    api_key_encryption_pass: str
    open_search_host: str
    model_config_cache_ttl: int
    ds_service_host: str
    ds_service_api_key: str
    max_rows: int = 50
    max_retries: int = 2
    json_logging: bool = True


def _fetch_remote_config() -> dict:
    url = os.getenv("CONFIG_SERVICE_URL")
    env = os.getenv("CONFIG_SERVICE_ENV")
    region = os.getenv("CONFIG_SERVICE_REGION")

    if not all([url, env, region]):
        raise EnvironmentError(
            "CONFIG_SERVICE_URL, CONFIG_SERVICE_ENV, and CONFIG_SERVICE_REGION must all be set"
        )

    logger.info("Fetching remote config | url={} env={} region={}", url, env, region)
    response = httpx.post(
        url,
        json={"serviceName": "analytics-whisperer", "env": env, "region": region},
        timeout=10.0,
    )
    response.raise_for_status()
    logger.info("Remote config fetched successfully | status={}", response.status_code)
    return response.json()["payload"]["configMap"]


def load_config(env: str) -> AppConfig:
    config_map = _fetch_remote_config()

    def get(name: str, default: str | None = None) -> str:
        value = config_map.get(name) or os.getenv(name.upper(), default)
        if value is None:
            logger.error("Required config '{}' is missing", name)
            raise EnvironmentError(f"Required config '{name}' is not set")
        logger.info("Loaded config '{}': {}", name, value)
        return str(value)

    return AppConfig(
        env=env,
        mysql_host=get("mysql_host"),
        mysql_port=int(get("mysql_port", "3306")),
        mysql_user=get("mysql_user"),
        mysql_password=get("mysql_password"),
        mysql_database=get("mysql_database"),
        data_service_secret_key=get("data_service_secret_key"),
        api_key_encryption_pass=get("api_key_encryption_pass"),
        open_search_host=get("open_search_host"),
        model_config_cache_ttl=int(get("model_config_cache_ttl")),
        ds_service_host=get("ds_service_host"),
        ds_service_api_key=get("ds_service_api_key"),
        data_service_host=get("data_service_host"),
        chroma_path=get("chroma_path", "/tmp/chroma_db"),
        max_rows=int(get("max_rows", "50")),
        max_retries=int(get("max_retries", "2")),
        json_logging=str(get("json_logging", "true")).lower() in ("true", "1"),
    )
