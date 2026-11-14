# ==============================================================================
# MIND-DM Production Backend Dockerfile (Render / Sovereign Cloud Container)
# Self-contained build context: Must be built from backend/ directory.
# Base Image: Python 3.12-slim
# Security: Non-root user (minddm:10001), zero embedded secrets.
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

COPY pyproject.toml requirements.txt ./
COPY src/ ./src/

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

# Security: Create unprivileged system user
RUN groupadd -g 10001 minddm && \
    useradd -u 10001 -g minddm -s /bin/false -m minddm

# Install minimal OS runtime dependencies (libpq for postgresql, curl for health checks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder stage
COPY --from=builder /install /usr/local

# Copy application source, migrations, and operational scripts
COPY --chown=minddm:minddm src/ /app/src/
COPY --chown=minddm:minddm scripts/ /app/scripts/
COPY --chown=minddm:minddm alembic.ini /app/alembic.ini
COPY --chown=minddm:minddm pyproject.toml /app/pyproject.toml

# Switch to non-root user
USER minddm

EXPOSE 10000 8000

# Health check probe against ASGI health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${PORT:-10000}/health/live || exit 1

# Production ASGI Entry Point (supports dynamic PORT injected by Render/PaaS)
CMD ["sh", "-c", "exec uvicorn mind_dm.api.app:app --host 0.0.0.0 --port ${PORT:-10000} --workers 2"]
