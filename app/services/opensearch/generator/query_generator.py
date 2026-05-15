import json
from openai import OpenAI
from app.models import OpenSearchQueryResult, Message
from app.services.opensearch.generator.prompts import SYSTEM_PROMPT

def generate_opensearch_query(
  client: OpenAI,
  model_name: str,
  question: str,
  context: list[Message],
  bot_reference_id: str
) -> OpenSearchQueryResult:
  user_message = {
    "role": "user",
    "content": question + "\n bot_reference_id: " + bot_reference_id
  }

  system_message = {
    "role": "system",
    "content": SYSTEM_PROMPT
  }

  previous_messages = context

  response = client.chat.completions.create(
    model=model_name,
    messages=[system_message] + previous_messages + [user_message],
    response_format={"type": "json_object"},
    max_completion_tokens=1024,
    temperature=0.0
  )

  raw = response.choices[0].message.content.strip()
  parsed = json.loads(raw)
  return OpenSearchQueryResult(**parsed)
