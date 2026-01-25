FROM python:3.12.7-slim AS base

ARG DEV=false
ENV VIRTUAL_ENV=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

FROM base AS builder

ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    POETRY_VIRTUALENVS_CREATE=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache

WORKDIR /app

# Install Poetry
RUN pip install poetry==2.2.1

# Copy only dependency files
COPY pyproject.toml poetry.lock ./

# Install dependencies with build cache
RUN --mount=type=cache,target=/tmp/poetry_cache \
    if [ "$DEV" = "true" ]; then \
        poetry install --with dev --no-root; \
    else \
        poetry install --without dev --no-root; \
    fi

FROM base AS runtime

COPY --from=builder ${VIRTUAL_ENV} ${VIRTUAL_ENV}

WORKDIR /app
COPY app ./app

ENV PYTHONUNBUFFERED=1 \
    PORT=8000 \
    PYTHONPATH=/app \
    DOCKER_CONTAINER=true

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
