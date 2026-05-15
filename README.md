# analytics-whisperer
Conversational agent for descriptive analytics using Text-to-SQL, exposed as a FastAPI service.

## Overview
This project turns the notebook playbook into an API endpoint that accepts a user query and conversation context,
generates SQL via Vanna, executes safely against MySQL, and returns a plain-English summary.

It supports **dev/qa/prod** environments via config files and is designed for **per-environment Lambda deployments**.

## Local Chat UI

For local testing, the server serves a built-in chat widget at:

```
GET /chat_whisperer_dialogue
```

Open `http://localhost:8000/chat_whisperer_dialogue` in your browser after starting the server. It provides a full chat interface that talks to the `POST /query` endpoint, maintains conversation context across turns (stored in `localStorage`), and lets you configure `bot_id`, `bot_reference_id`, and `channel` via the Settings panel.

> This route is only registered when `ENV=dev` — it is automatically absent in `qa` and `prod` deployments.

---

## API

### Endpoint
`POST /query`

### Input
```json
{
  "bot_id": "...",
  "bot_reference_id": "...",
  "channel": "...",
  "user_query": "How many conversations were there in the last 24 hours?",
  "conversation_context": [
    {"question": "...", "sql": "...", "summary": "..."}
  ]
}
```

### Output
```json
{
  "updated_conv_context": [
    {"question": "...", "sql": "...", "summary": "..."}
  ],
  "query_response": "Plain English summary of results.",
  "json_for_charting": {
    "table": {
      "columns": ["date", "conversation_count"],
      "rows": [["2026-03-18", 14223], ["2026-03-19", 15002]]
    },
    "highcharts": {
      "chart": {"type": "line"},
      "title": {"text": "How many conversations were there in the last 24 hours?"},
      "xAxis": {"type": "datetime", "title": {"text": "date"}},
      "yAxis": {"title": {"text": "value"}},
      "series": [
        {
          "name": "conversation_count",
          "data": [[1710720000000, 14223], [1710806400000, 15002]]
        }
      ],
      "tooltip": {"shared": true},
      "legend": {"enabled": true},
      "credits": {"enabled": false}
    },
    "chart_type": "line",
    "chart_reasoning": "Time series with a datetime column and numeric values."
  }
}
```

### Example cURL
```bash
curl -s -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "bot_id": "29cded70-ee26-470a-a9ed-3aad5805ba91",
    "bot_reference_id": "18a69f39-9112-4c4a-acce-d5210ea50c44",
    "channel": "NCW",
    "user_query": "How many conversations were there in the last 24 hours?",
    "conversation_context": []
  }'
```

## Configuration

Environment-specific config files live in `config/`:
- `config/dev.json`
- `config/qa.json`
- `config/prod.json`

The service loads a single environment configuration at startup using the `ENV` variable
(separate deployments per env). The API does **not** accept an `env` field anymore.

Sensitive values can be overridden via env vars:
- `OPENAI_API_KEY`
- `MYSQL_PASSWORD`

### Notes
- ChromaDB storage is isolated per **env / bot_reference_id / channel** to avoid cross-contamination.
- If `OPENAI_API_KEY` is missing for an env, the API returns a clear 400 error.

## Running Locally from Scratch

### 1. Install Anaconda

Download and install Anaconda for your OS from https://www.anaconda.com/download.

Verify the installation:
```bash
conda --version
```

### 2. Create a Python 3.12 environment

```bash
conda create -n analytics-whisperer python=3.12 -y
```

### 3. Activate the environment

```bash
conda activate analytics-whisperer
```

> All subsequent commands must be run inside this activated environment.

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Register the environment as a Jupyter kernel

```bash
python -m ipykernel install --user --name analytics-whisperer --display-name "Python (analytics-whisperer)"
```


### 6. Start the server

```bash
ENV=dev uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API is now available at `http://localhost:8000`.
To test via the chat UI, open `http://localhost:8000/chat_whisperer_dialogue` in your browser.

## Docker

### Build image
```bash
docker build -t analytics-whisperer:latest .
```

### Run container
```bash
docker run -p 8000:8000 \
  -e ENV=dev \
  -e OPENAI_API_KEY="your-key" \
  -e MYSQL_PASSWORD="your-db-password" \
  analytics-whisperer:latest
```

If you want to pin a specific config file in Docker, you can mount your own config directory:
```bash
docker run -p 8000:8000 \
  -e ENV=qa \
  -v $(pwd)/config:/app/config \
  -e OPENAI_API_KEY="your-key" \
  -e MYSQL_PASSWORD="your-db-password" \
  analytics-whisperer:latest
```

## Lambda Deployment (per environment)

We deploy a separate Lambda per environment (dev/qa/prod). Use the same container image with different env configs.

Suggested Lambda env vars:
- `ENV=dev|qa|prod` (selects config file at startup)
- `OPENAI_API_KEY`
- `MYSQL_PASSWORD`

### AWS Lambda (container image) steps
1. **Build and tag the image**
   ```bash
   docker build -t analytics-whisperer:latest .
   ```
2. **Create an ECR repo** (one-time)
   ```bash
   aws ecr create-repository --repository-name analytics-whisperer
   ```
3. **Login + push**
   ```bash
   AWS_ACCOUNT_ID=123456789012
   AWS_REGION=us-east-1
   aws ecr get-login-password --region $AWS_REGION | \
     docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

   docker tag analytics-whisperer:latest \
     $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/analytics-whisperer:latest
   docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/analytics-whisperer:latest
   ```
4. **Create Lambda from image**
   ```bash
   aws lambda create-function \
     --function-name analytics-whisperer-prod \
     --package-type Image \
     --code ImageUri=$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/analytics-whisperer:latest \
     --role arn:aws:iam::$AWS_ACCOUNT_ID:role/<lambda-execution-role>
   ```
5. **Set environment variables** (per env)
   ```bash
   aws lambda update-function-configuration \
     --function-name analytics-whisperer-prod \
     --environment "Variables={ENV=prod,OPENAI_API_KEY=***,MYSQL_PASSWORD=***}"
   ```
6. **Add API Gateway (HTTP API)**
   - Create an HTTP API in API Gateway and integrate with your Lambda function.
   - Set the route to `POST /query`.

Repeat steps 4–5 for `analytics-whisperer-dev` and `analytics-whisperer-qa` with `ENV=dev`/`ENV=qa`.

## ECS Deployment (Fargate)

1. **Push the Docker image to ECR** (use the same steps above).
2. **Create an ECS task definition** (Fargate):
   - Container image: `analytics-whisperer:latest`
   - Container port: `8000`
   - Env vars: `ENV`, `OPENAI_API_KEY`, `MYSQL_PASSWORD`
3. **Create a service** in an ECS cluster:
   - Launch type: Fargate
   - Desired tasks: 1+ per env
   - Attach an Application Load Balancer (ALB)
4. **Configure ALB listener**:
   - Forward `POST /query` to the service target group
5. **Per-env deployments**:
   - Create one service per env (dev/qa/prod)
   - Use separate task definitions or env vars per service

## Google Doc link
https://docs.google.com/document/d/1RTWb8_BBEQ7Gjmd9kdoqt2Re0E82RydWdzRgtGc5nZY/edit?usp=sharing

## Tests

Run unit tests with coverage (threshold 80%):
```bash
pytest
```
