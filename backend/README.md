# MIND-DM Backend

This directory is the self-contained FastAPI service root for Render.

## Service configuration

- **Render Root Directory:** `backend/`
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `uvicorn mind_dm.api.app:create_app --factory --host 0.0.0.0 --port $PORT --workers 2`
- **Migration command:** `python scripts/ops/run_migrations.py --target head`
- **Python:** 3.11 or 3.12

The Render service must not rely on files in the repository parent directory. The canonical Python application is in `src/mind_dm/`; Alembic is configured relative to this directory.

## Local development

From the repository root:

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install --upgrade pip
cd backend
pip install -r requirements.txt
pip install -e ".[dev]"
cd ..
PYTHONPATH=backend/src pytest -c backend/pyproject.toml
```

Run the API from this directory:

```bash
uvicorn mind_dm.api.app:create_app --factory --reload --host 0.0.0.0 --port 8000
```

## Required production environment

Configure these as Render environment variables. Do not commit values:

- `ENVIRONMENT=production`
- `SECRET_KEY`: cryptographically random secret, at least 32 characters; never use the example placeholder.
- `DATABASE_URL`: Render PostgreSQL connection string.
- `CORS_ORIGINS`: JSON array containing the exact Vercel origin(s), for example `["https://your-app.vercel.app"]`.
- `LOG_LEVEL=INFO`
- `PORT`: supplied by Render.

The application currently uses a development default for `SECRET_KEY` and `DATABASE_URL`; production deployment is not safe until both are overridden. Do not use wildcard credentialed CORS.

## Data and artifact boundary

Research datasets, notebooks, reports, model-training checkpoints and experiment outputs remain outside this service root. The current API inference path does not load a checked-in champion model file. Do not copy research artifacts into this directory.

Render filesystems may be ephemeral. Patient data, database backups and operational exports must use PostgreSQL and approved persistent/object storage; do not treat the service container filesystem as durable storage.

## Regression tests

The repository-wide test suite remains at `../tests/`. Its pytest configuration is in this directory's `pyproject.toml`; run it from the repository root with `pytest -c backend/pyproject.toml`.
