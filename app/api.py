import os
from loguru import logger
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from app import __version__, state
from app.models import QueryRequest, QueryResponse, LLMConfig, OpenSearchQueryResponse, OpenSearchQueryRequest, PromptUpdateRequest
from app.services.schema import MY_SCHEMA, BUSINESS_RULES, EXAMPLE_PAIRS
from app.dependencies.get_llm_config import get_llm_config
from app.services.ds_service.client import _USE_CASE
from app.services.opensearch.engine import get_result_from_opensearch
from app.services.vanna.engine import get_result_from_vanna

router = APIRouter(tags=["analytics"])


if os.getenv("ENV", "dev") == "dev":
    @router.get("/chat_whisperer_dialogue", include_in_schema=False)
    def chat_ui():
        return FileResponse("chat.html")

    @router.get("/prompt_editor", include_in_schema=False)
    def prompt_editor():
        return FileResponse("prompt_editor.html")


@router.get("/prompt/schema", include_in_schema=False)
def get_prompt_with_id_with_id_schema():
    return {"my_schema": MY_SCHEMA, "business_rules": BUSINESS_RULES, "example_pairs": EXAMPLE_PAIRS}


@router.get("/prompt/{prompt_id}")
def get_prompt_with_id_with_id(prompt_id: str, bot_id: str, use_case: str = _USE_CASE):
    if state.DS_SERVICE is None:
        raise HTTPException(status_code=500, detail="DS service not initialized")
    logger.info("Fetching prompt | prompt_id={} bot_id={} use_case={}", prompt_id, bot_id, use_case)
    return state.DS_SERVICE.get_prompt_with_id(bot_id=bot_id, prompt_id=prompt_id, use_case=use_case)


@router.get("/health")
def health():
    return {
        "name": "analytics-whisperer",
        "description": "Natural language to SQL analytics API",
        "version": __version__,
        "env": os.getenv("ENV", "unknown"),
    }

@router.post("/prompt")
def update_prompt(request: PromptUpdateRequest, use_case: str = _USE_CASE):
    if state.DS_SERVICE is None:
        raise HTTPException(status_code=500, detail="DS service not initialized")
    logger.info("Updating prompt | bot_id={} bot_ref_id={} mode={} use_case={}", request.bot_id, request.bot_ref_id, request.mode, use_case)
    return state.DS_SERVICE.create_prompt(
        bot_id=request.bot_id,
        prompt=request.prompt,
        bot_ref_id=request.bot_ref_id or "",
        mode=request.mode,
        use_case=use_case,
    )


@router.post("/query", response_model=QueryResponse)
def query_analytics(request: QueryRequest, llm_config: LLMConfig = Depends(get_llm_config)):
    config = state.CONFIG
    if config is None:
        raise HTTPException(status_code=500, detail="App config not initialized")
    if not llm_config.api_key or not llm_config.api_key.strip():
        raise HTTPException(
            status_code=400,
            detail=(
                "OPENAI_API_KEY is missing for data manager's model configuration '{env}'. "
                "Set api_key in data manager for model '{llm_config.model_name}'."
            ).format(env=config.env, llm_config=llm_config),
        )
    logger.info(
        "Starting analytics query | bot_id={} bot_reference_id={} env={} channel={} timezone={} query={}",
        request.bot_id, request.bot_reference_id, request.env, request.channel,
        request.timezone or "UTC", request.user_query,
    )
    return get_result_from_vanna(request=request, llm_config=llm_config, config=config)


@router.delete("/cache/vanna")
def clear_vanna_cache(bot_id: str = None):
    if bot_id:
        removed = [key for key in list(state.VANNA_CACHE) if key.endswith(f"/{bot_id}")]
        for key in removed:
            del state.VANNA_CACHE[key]
        logger.info("Cleared {} Vanna cache entries for bot_id={}", len(removed), bot_id)
        return {"cleared": removed}
    else:
        count = len(state.VANNA_CACHE)
        state.VANNA_CACHE.clear()
        logger.info("Cleared all {} Vanna cache entries", count)
        return {"cleared": count}


@router.post("/query/v2", response_model=OpenSearchQueryResponse)
def query_analytics_opensearch(request: OpenSearchQueryRequest, llm_config: LLMConfig = Depends(get_llm_config)):
    result = get_result_from_opensearch(
        client=state.DATA_MANAGER_SERVICE.get_openai_client(request.bot_id),
        model_name=llm_config.model_name,
        question=request.user_query,
        conversation_id=request.conversation_id,
        bot_reference_id=request.bot_reference_id
    )
    return result