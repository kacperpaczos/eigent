FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

WORKDIR /app

# curl for healthcheck; chromium for CDP browser capability
RUN apt-get update -o Acquire::Retries=3 && apt-get install -y --no-install-recommends \
    curl \
    chromium \
    fonts-liberation \
    libnss3 \
    libxss1 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

ENV UV_COMPILE_BYTECODE=0
ENV UV_LINK_MODE=copy

COPY backend/pyproject.toml backend/uv.lock ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-install-project --no-dev

COPY backend/ /app/

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-dev

ENV PATH="/app/.venv/bin:$PATH"

RUN mkdir -p /app/runtime /root/.eigent/workspace /root/.eigent/fallback/camel_logs \
    /root/.eigent/browser_profiles

COPY eigent-brain/start.sh /app/start.sh
RUN chmod +x /app/start.sh

EXPOSE 5001

HEALTHCHECK --interval=30s --timeout=10s --retries=5 --start-period=120s \
    CMD curl -f http://localhost:5001/health || exit 1

CMD ["/app/start.sh"]
