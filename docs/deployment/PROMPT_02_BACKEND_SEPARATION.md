# Prompt 02 — Backend Service-Root Separation

**Branch:** `deployment/prompt-02-backend`  
**Target service root:** `backend/` (Render)  
**Canonical Python import:** `mind_dm`

## Implemented

- Moved all 297 tracked files in `src/mind_dm/` into `backend/src/mind_dm/`, preserving the Python import package name.
- Moved the Python project manifest and UV lockfile into `backend/`.
- Moved Alembic configuration and migration runner into `backend/`; the Alembic script path resolves to `src/mind_dm/data_platform/migrations` from the backend working directory.
- Added a backend-only production dependency file for the API, Alembic, SQLAlchemy, PostgreSQL driver and Gunicorn.
- Moved the Dockerfile and Procfile into the backend service root and rewrote the Docker build for a backend-local context.
- Added a backend environment template and service README.
- Updated root CI install/import/test paths, operations path assertions, migration config references and local Docker Compose backend build context.
- Preserved the six non-canonical `src/*` research/compatibility trees at repository root; they are outside the Render build context.
- Kept datasets, research configs, training artifacts, reports and docs outside the backend root.

## Legacy source-tree disposition

These paths are intentionally retained outside both deploy roots. They are not included in the backend Docker build context:

| Existing path | Disposition | Reason |
|---|---|---|
| `src/data/` | Retain at repository root | Legacy sequence/data helpers; preserve compatibility pending consumer inventory |
| `src/experiments/` | Retain at repository root | Research experiment entry points |
| `src/labeling/` | Retain at repository root | Legacy compatibility surface pending import/use audit |
| `src/models/` | Retain at repository root | Research model implementations and compatibility imports |
| `src/optimization/` | Retain at repository root | Research optimization modules |
| `src/training/` | Retain at repository root | Legacy trainer/checkpoint utilities and compatibility imports |

These trees are not deleted or copied into Render. A future cleanup can relocate them into a dedicated `research/` tree after tests and historical commands have been updated.

## Service configuration

| Setting | Value |
|---|---|
| Render Root Directory | `backend/` |
| Install | `pip install -r requirements.txt` |
| Start | `uvicorn mind_dm.api.app:create_app --factory --host 0.0.0.0 --port $PORT --workers 2` |
| Alembic config | `backend/alembic.ini` |
| Migrations | `python scripts/ops/run_migrations.py --target head` from backend root |
| Python | 3.11 or 3.12 |

## Safety and known follow-up

- No patient dataset, serialized training checkpoint or research artifact was moved into the backend root.
- No default development key or database URL is suitable for production. Set strong Render environment values before deployment.
- Do not use the Render ephemeral filesystem for persistent patient backups.
- The API's inference path currently uses in-process scoring logic; no champion model artifact has been staged for serving.
- The research transformation pipeline has a default path under root `configs/`; no broad config copy was made. Confirm any request-path dependency before production.
- The root migration runner remains as a compatibility utility for repository-level operations tests and delegates to the backend-local Alembic config when run from the repository root.

## Verification checklist

- [ ] GitHub Actions Python 3.11 and 3.12 suite
- [ ] Ruff and mypy
- [ ] Vite production build and Vitest
- [ ] Playwright E2E
- [ ] Docker build using `backend/` as context
- [ ] Alembic discovery and dry-run from backend root
- [ ] Independent clean Render-root install without parent-directory files
