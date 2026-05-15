import os
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
from fastapi import FastAPI
from mangum import Mangum
from app.api import router
from app.config import load_config
from app.logging_config import init_logging
from app import state
from app.services.opensearch.client.opensearch_client import OpensearchClient

def create_app() -> FastAPI:
    # Load configuration once at startup based on ENV.
    env = os.getenv("ENV", "dev")
    state.CONFIG = load_config(env)
    # Initialize structured logging (JSON by default) before serving requests.
    init_logging(json_logging=state.CONFIG.json_logging)
    # Initialize MySQL connection pool once at startup.
    from mysql.connector.pooling import MySQLConnectionPool
    state.DB_POOL = MySQLConnectionPool(
        pool_name="analytics_pool",
        pool_size=5,
        host=state.CONFIG.mysql_host,
        port=state.CONFIG.mysql_port,
        user=state.CONFIG.mysql_user,
        password=state.CONFIG.mysql_password,
        database=state.CONFIG.mysql_database,
    )
    # Initialize DataManagerService at startup so first request doesn't pay init cost.
    from app.services.llm_config import DataManagerService
    state.DATA_MANAGER_SERVICE = DataManagerService(
        base_url=state.CONFIG.data_service_host,
        secret_key=state.CONFIG.data_service_secret_key,
        ttl=state.CONFIG.model_config_cache_ttl,
    )

    state.OPENSEARCH_CLIENT = OpensearchClient(
        host=state.CONFIG.open_search_host
    )
    from app.services.ds_service.client import DSService
    state.DS_SERVICE = DSService(
        base_url=state.CONFIG.ds_service_host,
        api_key=state.CONFIG.ds_service_api_key,
    )
    app = FastAPI(title="Analytics Whisperer API", version="1.0.0")
    app.include_router(router)
    return app


app = create_app()
handler = Mangum(app)
