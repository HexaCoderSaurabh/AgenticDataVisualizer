#!/bin/bash
LAMBDA_URL=https://g52r4bmbqarzup4floy4mcslne0dgxgm.lambda-url.us-east-1.on.aws
BOT_ID="${1}"
BOT_REF_ID="${2}"
CHANNEL="${3}"
Q="${4}"

curl -s -X POST "${LAMBDA_URL}/query" \
    -H "Content-Type: application/json" \
    -d "{
  \"bot_id\": \"${BOT_ID}\",
  \"bot_reference_id\": \"${BOT_REF_ID}\",
  \"channel\": \"${CHANNEL}\",
  \"user_query\": \"${Q}\",
  \"conversation_context\": []
}"
