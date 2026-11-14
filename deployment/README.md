# Deployment Support Infrastructure

This directory contains configuration, scripts, and monitoring templates supporting MIND-DM deployments across local development, staging, and production environments.

---

## Directory Structure

- `docker/`: Docker Compose configurations and container definitions for multi-service local environments.
- `local-development/`: Scripts and local override files for setting up local development instances.
- `monitoring/`: Prometheus, Grafana, and health-check monitoring definitions.
- `scripts/`: Deployment orchestration, health verification, and rollback drill automation.

---

## Deployment Targets

1. **Frontend (Vercel)**:
   - Root: `frontend/`
   - Build Command: `npm run build`
   - Output: `dist/`
   - Configuration: `frontend/vercel.json`

2. **Backend (Render)**:
   - Root: `backend/`
   - Specification: `render.yaml`
   - Process Types: `web` (Uvicorn) and `release` (Alembic database migrations)
   - Configuration: `backend/pyproject.toml`
