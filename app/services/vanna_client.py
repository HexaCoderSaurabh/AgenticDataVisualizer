import os
from loguru import logger
from vanna.openai import OpenAI_Chat
from vanna.chromadb import ChromaDB_VectorStore


class MySQLChatbot(ChromaDB_VectorStore, OpenAI_Chat):
    def __init__(self, config=None):
        logger.info(
            "Initializing MySQLChatbot | model={} chroma_path={}",
            config.get("model") if config else None,
            config.get("path") if config else None,
        )
        ChromaDB_VectorStore.__init__(self, config=config)
        OpenAI_Chat.__init__(self, config=config)
        logger.info("MySQLChatbot initialized (ChromaDB + OpenAI backends ready)")


def build_vanna_client(api_key: str, model: str, chroma_path: str):
    logger.info("Building Vanna client | model={} chroma_path={}", model, chroma_path)
    os.environ["ANONYMIZED_TELEMETRY"] = "False"
    client = MySQLChatbot(
        config={
            "api_key": api_key,
            "model": model,
            "path": chroma_path,
            "temperature": 0.0,
            "anonymized_telemetry": False
        }
    )
    logger.info("Vanna client built successfully")
    return client
