# MIND-DM backend container. Build context: backend/
FROM python:3.12-slim AS builder

WORKDIR /build
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md requirements.txt ./
COPY src/ ./src/
RUN python -m pip install --upgrade pip setuptools wheel && \
    pip install --prefix=/install -r requirements.txt

FROM python:3.12-slim AS runner
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    ENVIRONMENT=production \
    PORT=8000

RUN groupadd -g 10001 minddm && \
    useradd -u 10001 -g minddm -s /usr/sbin/nologin -m minddm

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /install /usr/local
COPY --chown=minddm:minddm src/ /app/src/
COPY --chown=minddm:minddm scripts/ /app/scripts/
COPY --chown=minddm:minddm alembic.ini /app/alembic.ini
COPY --chown=minddm:minddm pyproject.toml /app/pyproject.toml

USER minddm
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health/live || exit 1

CMD ["uvicorn", "mind_dm.api.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
