# syntax=docker/dockerfile:1.7
# Multi-stage build: dependencies are resolved with uv in a builder stage, and only the
# virtual environment and source are copied into a slim runtime image.

FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev

FROM python:3.12-slim AS runtime
RUN useradd --create-home --uid 10001 pitwall \
 && mkdir -p /data/cache && chown pitwall:pitwall /data/cache
WORKDIR /app
COPY --from=builder --chown=pitwall:pitwall /app /app
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PITWALL_CACHE_DIR=/tmp/pitwall-cache \
    PORT=8000
USER pitwall
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/api/v1/health', timeout=4)"
# Render (and most PaaS hosts) inject $PORT; default to 8000 locally.
CMD ["sh", "-c", "uvicorn pitwall.main:create_app --factory --host 0.0.0.0 --port ${PORT} --proxy-headers"]
