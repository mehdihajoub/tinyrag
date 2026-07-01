# ---- build stage ----
    FROM python:3.12-slim AS build
    COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
    WORKDIR /app
    COPY pyproject.toml uv.lock ./
    RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev --no-install-project
    
    # ---- runtime stage ----
    FROM python:3.12-slim
    WORKDIR /app
    COPY --from=build /app/.venv /app/.venv
    ENV PATH="/app/.venv/bin:$PATH"
    COPY app/ ./app/
    COPY docs/ ./docs/
    EXPOSE 8000
    CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]