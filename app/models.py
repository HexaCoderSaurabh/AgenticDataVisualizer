from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator
from app.core.crypto import decrypt_api_key
from app import state
from typing import Any

class ConversationTurn(BaseModel):
    question: str
    sql: Optional[str] = None
    summary: Optional[str] = None


class QueryRequest(BaseModel):
    bot_id: str
    conversation_id: Optional[str] = None
    bot_reference_id: str
    channel: Optional[str] = None
    env: Optional[str] = "LIVE"
    timezone: Optional[str] = "UTC"
    user_query: str
    conversation_context: List[ConversationTurn] = Field(default_factory=list)

class OpenSearchQueryRequest(BaseModel):
    bot_id: Optional[str] = None
    bot_reference_id: str
    conversation_id: Optional[str] = None   # None = new session
    channel: Optional[str] = None
    timezone: Optional[str] = "UTC"
    user_query: str
    clarifications: Optional[str] = None
    conversation_context: Optional[Any] = None

class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str
class OpenSearchQueryResult(BaseModel):
    status: Literal["success", "needs_clarification"]
    dsl: Optional[dict] = None
    clarification: Optional[list[str]] = None

class OpenSearchQueryResponse(BaseModel):
    conversation_id: str                         
    updated_conv_context: List[Message]      
    query_response: str
    clarification: Optional[list[str]] = None    
    json_for_charting: Optional[dict] = None     


class QueryResponse(BaseModel):
    updated_conv_context: List[ConversationTurn]
    query_response: str
    json_for_charting: Optional[dict] = None

class PromptUpdateRequest(BaseModel):
    bot_id: str
    bot_ref_id: Optional[str] = ""
    prompt: str
    mode: Optional[str] = "SANDBOX"


class LLMConfig(BaseModel):
    model_name: str
    api_key: str

    @model_validator(mode="before")
    @classmethod
    def extract_fields(cls, data: dict) -> dict:
        credentials = data["selectedGenerativeAIAlgorithm"]["genAiIntegration"]["credentials"]
        return {
            "model_name": data["selectedGenerativeAIAlgorithm"]["generativeAIModels"][0]["modelName"],
            "api_key": decrypt_api_key(
                encrypted_key=credentials["apiKey"],
                iv=credentials["base64EncoderByteArray"],
                password=state.CONFIG.api_key_encryption_pass,
            ),
        }
