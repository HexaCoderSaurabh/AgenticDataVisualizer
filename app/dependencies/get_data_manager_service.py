from loguru import logger
from app import state
from app.services.llm_config import DataManagerService

def get_data_manager_service() -> DataManagerService:
    if state.DATA_MANAGER_SERVICE is None:
        logger.info("Initializing DataManagerService | base_url={} ttl={}", state.CONFIG.data_service_host, state.CONFIG.model_config_cache_ttl)
        state.DATA_MANAGER_SERVICE = DataManagerService(
            base_url=state.CONFIG.data_service_host,
            secret_key=state.CONFIG.data_service_secret_key,
            ttl=state.CONFIG.model_config_cache_ttl,
        )
        logger.info("DataManagerService initialized")
    return state.DATA_MANAGER_SERVICE.get_llm_config()