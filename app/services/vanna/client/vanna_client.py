import os
from loguru import logger
from vanna.openai import OpenAI_Chat
from vanna.chromadb import ChromaDB_VectorStore


_NOT_ANSWERABLE_RULE = (
    "\n\nCRITICAL: If the question references any metric, table, column, or concept "
    "that does not exist in the schema provided above, respond with exactly: NOT_ANSWERABLE\n"
    "Do NOT attempt to map unknown terms to existing tables. "
    "Do NOT generate SQL for unknown or invented concepts."
)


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

    def generate_sql(self, question: str, **kwargs) -> str:
        lookup_question = kwargs.pop("lookup_question", question)
        question_sql_list = self.get_similar_question_sql(lookup_question)
        ddl_list = self.get_related_ddl(lookup_question)
        doc_list = self.get_related_documentation(lookup_question)
        prompt = self.get_sql_prompt(
            initial_prompt=self.config.get("initial_prompt") if self.config else None,
            question=question,
            question_sql_list=question_sql_list,
            ddl_list=ddl_list,
            doc_list=doc_list,
        )
        response = self.submit_prompt(prompt)
        return self.extract_sql(response)

    def get_sql_prompt(self, initial_prompt, question, question_sql_list, ddl_list, doc_list, **kwargs):
        message_log = super().get_sql_prompt(
            initial_prompt=initial_prompt,
            question=question,
            question_sql_list=question_sql_list,
            ddl_list=ddl_list,
            doc_list=doc_list,
            **kwargs,
        )
        if message_log and message_log[0].get("role") == "system":
            message_log[0]["content"] += _NOT_ANSWERABLE_RULE
        return message_log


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
