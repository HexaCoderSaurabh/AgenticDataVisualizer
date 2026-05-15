.PHONY: install lock updateEnv \
    docker-login build upload deploy all docker-clean docker-test-local docker-test \
    lambda-health lambda-test-run

PROJECT_NAME := analytics-whisperer-lambda

# Default deployment target (can be overridden via DEPLOY=dev, DEPLOY=qa, or DEPLOY=usprod)
DEPLOY ?= dev

# Set ENV and REGION based on DEPLOY parameter
ifeq ($(DEPLOY),dev)
    ENV = dev
    REGION = us-east-1
else ifeq ($(DEPLOY),qa)
    ENV = qa
    REGION = us-east-1
    LAMBDA_URL ?= https://wgqhmvffjfakrgh72qrjckwvw40vjmqn.lambda-url.us-east-1.on.aws
else ifeq ($(DEPLOY),usprod)
    ENV = usprod
    REGION = us-east-1
    LAMBDA_URL ?= https://g52r4bmbqarzup4floy4mcslne0dgxgm.lambda-url.us-east-1.on.aws
else
    $(error Invalid DEPLOY value: $(DEPLOY). Use 'dev', 'qa', or 'usprod')
endif

FUNCTION_NAME := $(PROJECT_NAME)-$(ENV)

# Docker variables
AWS_ACCOUNT_ID ?= 817265962114
ECR_REPO_NAME  ?= analytics-whisperer-lambda
IMAGE_TAG      ?= $(ENV)

ECR_URI = $(AWS_ACCOUNT_ID).dkr.ecr.$(REGION).amazonaws.com/$(ECR_REPO_NAME)


help:
	@echo "Current AWS Profile : $(AWS_PROFILE)"
	@echo "Project Name        : $(PROJECT_NAME)"
	@echo "Lambda Function Name: $(FUNCTION_NAME)"
	@echo "ECR URI             : $(ECR_URI)"
	@echo "Deploy              : make all DEPLOY=$(DEPLOY)"

install:
	uv sync

lock:
	uv lock

updateEnv:
	aws lambda update-function-configuration \
		--function-name $(FUNCTION_NAME) \
		--region $(REGION) \
		--environment file://./env.$(ENV).json

docker-login:
	@echo "Authenticating Docker with ECR..."
	aws ecr get-login-password --region $(REGION) | \
		docker login --username AWS --password-stdin $(AWS_ACCOUNT_ID).dkr.ecr.$(REGION).amazonaws.com

build:
	@echo "Building Docker image for x86-64 (Lambda compatible)..."
	docker build --platform linux/amd64 -t $(ECR_REPO_NAME):$(IMAGE_TAG) .
	docker tag $(ECR_REPO_NAME):$(IMAGE_TAG) $(ECR_URI):$(IMAGE_TAG)

upload:
	@echo "Pushing image to ECR..."
	docker push $(ECR_URI):$(IMAGE_TAG)

deploy:
	@echo "Updating Lambda function with new Docker image..."
	aws lambda update-function-code \
		--function-name $(FUNCTION_NAME) \
		--image-uri $(ECR_URI):$(IMAGE_TAG) \
		--region $(REGION)

all: docker-login build upload deploy
	@echo "Done. $(FUNCTION_NAME) updated with latest image."

docker-clean:
	@echo "Removing local Docker images..."
	docker rmi $(ECR_REPO_NAME):$(IMAGE_TAG) $(ECR_URI):$(IMAGE_TAG) || true

docker-test-local:
	@echo "Running container locally on port 9000..."
	docker run --rm -p 9000:8080 \
		$(shell python3 -c "import json; d=open('env.$(ENV).json').read(); v=json.loads(d)['Variables']; print(' '.join(f'-e {k}={val}' for k,val in v.items()))") \
		$(ECR_REPO_NAME):$(IMAGE_TAG)

docker-test:
	@echo "Testing local Lambda runtime emulator..."
	curl -s -X POST "http://localhost:9000/2015-03-31/functions/function/invocations" \
		-H "Content-Type: application/json" \
		-d '{"httpMethod":"POST","path":"/query","headers":{"Content-Type":"application/json"},"body":"{\"bot_id\":\"test\",\"bot_reference_id\":\"test\",\"channel\":\"NCW\",\"user_query\":\"how many conversations today?\",\"conversation_context\":[]}"}'

lambda-health:
	curl -s "$(LAMBDA_URL)/health"

# Query args: BOT_ID, BOT_REF_ID, CHANNEL, Q
BOT_ID    ?= test
BOT_REF_ID ?= test
CHANNEL   ?= NCW
Q         ?= how many conversations were there in the last 24 hours?

lambda-test-run:
	./scripts/query.sh "$(LAMBDA_URL)" "$(BOT_ID)" "$(BOT_REF_ID)" "$(CHANNEL)" "$(Q)"
