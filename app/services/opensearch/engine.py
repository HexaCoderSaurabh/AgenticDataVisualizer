from openai import OpenAI
from typing import List, Dict
from .generator.query_generator import generate_opensearch_query
from app import state
import uuid
from ...models import Message, OpenSearchQueryResponse
from ..summarizer import summarize_results_opensearch

def get_result_from_opensearch(
  client: OpenAI,
  model_name: str,
  question: str,
  conversation_id: str,
  bot_reference_id: str
) -> any:
  
  conv_id = str(uuid.uuid4()) if not conversation_id else conversation_id

  if (conv_id not in state.SESSION_STORE):
    state.SESSION_STORE[conv_id] = []

  context = state.SESSION_STORE.get(conv_id, [])
  response = generate_opensearch_query(
      client=client,
      model_name=model_name,
      question=question,
      context=context,
      bot_reference_id=bot_reference_id
  )

  state.SESSION_STORE[conv_id].append(Message(role="assistant", content=question))

  if response.status == "needs_clarification":
    # Store the assistant's request for clarification in the session context
    state.SESSION_STORE[conv_id].append(Message(role="assistant", content="\n".join(response.clarification)))
    return OpenSearchQueryResponse(
        conversation_id=conv_id,
        status="needs_clarification",
        query_response="\n".join(response.clarification),
        updated_conv_context=state.SESSION_STORE[conv_id]
    )
  else:
    # Store the successful query in the session context
    state.SESSION_STORE[conv_id].append(Message(role="assistant", content=str(response.dsl)))

  opensearch_response = state.OPENSEARCH_CLIENT.run_query(
    index="analytics_conversation_metadata",
    body=response.dsl,
    routing=bot_reference_id
  )

  summary_response = summarize_results_opensearch(
    client=client,
    model=model_name,
    question=question,
    dsl=response.dsl,
    opensearch_response=opensearch_response
  )
  return OpenSearchQueryResponse(
        conversation_id=conv_id,
        status="success",
        query_response=str(summary_response.get("summary", "")),
        dsl_used=response.dsl,
        updated_conv_context=state.SESSION_STORE[conv_id]
    )
