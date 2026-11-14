# ==============================================================================
# MIND-DM Production Backend Dockerfile (Root Context)
# Base Image: Python 3.12-slim
# ==============================================================================

# STAGE 1: Builder
FROM python:3.12-slim AS builder

WORKDIR /build

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/pyproject.toml backend/requirements.txt ./
COPY backend/src/ ./src/

RUN pip install --upgrade pip setuptools wheel && \
    pip install --prefix=/install -r requirements.txt && \
    pip install --prefix=/install . --no-deps

# STAGE 2: Minimal Production Runtime
FROM python:3.12-slim AS runner

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_ENV=production \
    PORT=10000

RUN groupadd -g 10001 minddm && \
    useradd -u 10001 -g minddm -s /bin/false -m minddm

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /install /usr/local
COPY --chown=minddm:minddm backend/src/ /app/src/
COPY --chown=minddm:minddm backend/scripts/ /app/scripts/
COPY --chown=minddm:minddm backend/alembic.ini /app/alembic.ini
COPY --chown=minddm:minddm backend/pyproject.toml /app/pyproject.toml

USER minddm

EXPOSE 10000 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${PORT:-10000}/health/live || exit 1

CMD ["sh", "-c", "exec uvicorn mind_dm.api.app:app --host 0.0.0.0 --port ${PORT:-10000} --workers 2"]
