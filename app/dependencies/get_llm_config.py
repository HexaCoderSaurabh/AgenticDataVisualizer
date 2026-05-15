from loguru import logger
from app import state
from app.models import QueryRequest, LLMConfig
from app.services.llm_config import DataManagerService


def get_llm_config(request: QueryRequest) -> LLMConfig:
    if state.DATA_MANAGER_SERVICE is None:
        logger.info("Initializing DataManagerService | base_url={} ttl={}", state.CONFIG.data_service_host, state.CONFIG.model_config_cache_ttl)
        state.DATA_MANAGER_SERVICE = DataManagerService(
            base_url=state.CONFIG.data_service_host,
            secret_key=state.CONFIG.data_service_secret_key,
            ttl=state.CONFIG.model_config_cache_ttl,
        )
        logger.info("DataManagerService initialized")
    logger.info("Fetching LLM config | bot_id={}", request.bot_id)
    config = state.DATA_MANAGER_SERVICE.get_llm_config(request.bot_id)
    logger.info("LLM config resolved | model_name={}", config.model_name)
    return config
