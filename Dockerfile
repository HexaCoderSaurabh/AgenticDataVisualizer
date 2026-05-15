FROM public.ecr.aws/lambda/python:3.12

# Copy the uv binary from its official image — no uv installation needed at runtime
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Copy dependency files first so Docker can cache this layer
# This layer only re-runs when pyproject.toml or uv.lock changes
COPY pyproject.toml uv.lock ./

# Export pinned deps from lockfile and install into the Lambda Python environment
RUN uv export --frozen --no-dev --no-hashes -o /tmp/requirements.txt \
    && pip install --no-cache-dir -r /tmp/requirements.txt

COPY app ./app

CMD ["app.main.handler"]
