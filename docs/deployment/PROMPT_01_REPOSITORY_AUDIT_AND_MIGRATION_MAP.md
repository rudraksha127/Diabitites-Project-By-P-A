# Prompt 01 — Repository Audit & Deployment Migration Map

**Repository:** `rudraksha127/Diabitites-Project-By-P-A`  
**Baseline branch:** `main`  
**Baseline commit:** `3f58c8f50e438107aa06f8f4eb1162f7fcb7b4a2`  
**Audit date:** 2026-11-13  
**Prompt status:** Audit complete — no application files moved or modified  
**Target deployment:** Vercel (`frontend/`) + Render (`backend/`)

---

## 1. Executive decision

MIND-DM should remain a **single GitHub monorepo with two independently deployable application roots**:

- `frontend/` — React + TypeScript + Vite, deployed as a Vercel project.
- `backend/` — Python + FastAPI application, deployed as a Render Web Service.

Research, data and documentation should remain outside both deployment roots. The repository must not become two repositories, and the research workspace must not be copied into either service just to make deployment work.

This audit is the source-of-truth migration map for Prompts 02–04. It does not authorize bulk file moves or deletion.

## 2. Repository baseline

The recursive Git tree at the audit baseline contained **1,861 entries**. The main groups are:

| Current path | Audit observation | Deployment treatment |
|---|---|---|
| `.agents/` | Engineering-agent guidance | Keep at repository root |
| `.github/` | CI, staging and production workflows | Keep at root; update path assumptions in Prompt 04 |
| `MIND-DM-Antigravity-Autonomous-Handoff-v2.0/` | Historical master blueprint and handoff archive | Keep outside service roots |
| `artifacts/` | Experiment, benchmark and profiling outputs | Keep outside service roots |
| `configs/` | 97 YAML configuration files across datasets, models, experiments, preprocessing, tasks and temporal processing | Research configs stay outside service roots; only proven runtime configs may be copied into backend |
| `data/` | Dataset manifests and protected/local data locations | Keep outside service roots; never ship private datasets |
| `docs/` | 430 documentation files | Keep at root |
| `frontend/` | 95 tracked files, Vite app, tests and Playwright assets | Vercel root |
| `reports/` | Historical and generated reports | Keep outside service roots |
| `schemas/` | Canonical JSON schemas | Runtime-required schemas move to backend; research-only schemas stay outside |
| `scripts/` | 41 tracked script files, mixing research, dataset, profiling, model and operations tasks | Split by responsibility |
| `src/` | Seven top-level source areas, including canonical package and older parallel trees | Canonical Python application moves into backend; legacy trees require classification |
| `tests/` | 131 tracked Python test files | Keep in repository for verification; update Python path and test references during migration |
| Root completion reports | 39 `V2-Pxx_COMPLETION_REPORT.md` files | Keep as project history; do not bundle into deploy images |

### Current Python source layout

The repository has these top-level source areas:

```text
src/
├── data/
├── experiments/
├── labeling/
├── mind_dm/          # Canonical application package
├── models/
├── optimization/
└── training/
```

The canonical application is `src/mind_dm/`. It contains the API, clinical, registry, medications, data platform, data engineering, feature engineering, models, inference, evaluation, security and related domain packages.

The parallel `src/models/`, `src/training/`, `src/optimization/`, `src/experiments/`, `src/data/` and `src/labeling/` trees must be classified against the repository audit manifest, imports and tests. Do not merge or delete them merely because `src/mind_dm/` exists.

## 3. Frontend audit

### Current structure and stack

- Root: `frontend/`
- React 18.3, TypeScript 5.4, Vite 5
- Package manager manifest and lockfile: `frontend/package.json`, `frontend/package-lock.json`
- Build command: `npm run build`
- Build output: `frontend/dist/`
- Unit tests: `frontend/src/tests/` via Vitest
- Browser tests: `frontend/e2e/` via Playwright
- Vite dev proxy: `/api` and `/health` to `http://localhost:8000`

### Deployment blockers to resolve in Prompt 03/04

1. **API URL is not environment-driven yet.**  
   `frontend/src/api/client.ts` constructs `new MindDmApiClient()`; its default base URL is an empty string. The existing build workflows set `VITE_API_BASE_URL`, but the API client does not read that variable. Add typed access to `import.meta.env.VITE_API_BASE_URL`, with an explicit local-development fallback.

2. **The Vite proxy is development-only.**  
   Vercel static hosting will not use the Vite dev proxy. Browser requests must target the deployed Render API origin through `VITE_API_BASE_URL`.

3. **SPA deep-link fallback is not configured.**  
   There is no `frontend/vercel.json` yet. Once `/workflow` and patient subpage URLs are implemented, configure Vercel rewrites so direct navigation and refresh resolve to the SPA entry point.

4. **The current route inventory is not a route implementation.**  
   `frontend/src/routes/routes.ts` is an application route metadata list. `frontend/src/App.tsx` is a 925-line composition/state file and the package does not currently declare React Router. Direct URL routing, patient route nesting and `/workflow` must be implemented deliberately; do not assume the route inventory already provides browser routing.

5. **The current frontend includes multiple UI modes.**  
   `frontend/src/components/diarisk/` and `frontend/src/components/dashboard/` contain separate dashboard surfaces. Prompt 03 must preserve useful existing components while decomposing by feature. Do not remove the enterprise/clinical flows without a route and test inventory.

6. **Tracked Playwright output is in the frontend tree.**  
   `frontend/e2e-results/` contains generated reports/screenshots. Keep these as QA evidence only; exclude generated traces and bulky output from deployment/build inputs where possible.

### Frontend migration map

| Current path | Proposed destination |
|---|---|
| `frontend/src/main.tsx` | `frontend/src/main.tsx` (retain entry point) |
| `frontend/src/App.tsx` | `frontend/src/app/App.tsx`, introduced through a compatibility wrapper during refactor |
| `frontend/src/routes/` | `frontend/src/app/routes/` |
| `frontend/src/components/ui/` | `frontend/src/components/ui/` |
| Shared layout components currently in `components/` | `frontend/src/components/layout/` |
| `frontend/src/components/diarisk/` | Split across `frontend/src/features/overview/`, `health-timeline/`, `medication-response/`, `risk-prediction/`, `early-warnings/`, `data-quality/` and `care-plan/` |
| `frontend/src/components/patient/` | `frontend/src/features/patients/` |
| `frontend/src/components/medication/` | `frontend/src/features/medication-response/` |
| `frontend/src/components/dashboard/` | `frontend/src/features/overview/` and shared clinical-review components |
| `frontend/src/components/inference/` | `frontend/src/features/risk-prediction/` |
| `frontend/src/components/interop/` | Retain as a separate integration feature or shared clinical integration area |
| `frontend/src/components/portal/` | Preserve existing patient-portal scope; do not mix it into the clinician patient workspace |
| `frontend/src/api/` | `frontend/src/services/api/` plus shared API types |
| `frontend/src/styles/` | `frontend/src/styles/` (retain tokens and existing theme baseline) |
| `frontend/src/tests/` | `frontend/src/tests/` or feature-adjacent tests, preserving test IDs and coverage |
| `frontend/e2e/` | `frontend/e2e/` (retain Playwright flows) |
| `frontend/vite.config.ts`, `tsconfig.json`, `index.html` | Keep at `frontend/` root |
| `frontend/package.json`, `package-lock.json` | Keep at `frontend/` root |
| Missing | Add `frontend/vercel.json` for SPA rewrites |

The feature folders are a destination map, not a claim that those pages have already been implemented.

## 4. Backend audit

### Current runtime entry

- Canonical package: `src/mind_dm/`
- FastAPI module: `src/mind_dm/api/app.py`
- The module exports both `create_app()` and an `app = create_app()` singleton.
- Existing route groups include system, auth, patients, medications, clinical, inference, interoperability, patient portal, admin and security operations.
- The health endpoints are registered through the system route group.

### Python packaging and dependency findings

- Root `pyproject.toml` defines package metadata and setuptools discovery with `where = ["src"]`.
- Root `uv.lock` is the Python lockfile (approximately 457 KB).
- Supported Python range is `>=3.11,<3.13`.
- The optional `api` extra currently contains FastAPI and Uvicorn.
- The current Dockerfile separately installs Uvicorn, Gunicorn, `psycopg2-binary` and Alembic after installing the package.
- Database/migration dependencies must be explicitly included in the Render production dependency set; do not assume `pip install -e ".[api]"` currently installs every dependency needed by migrations and PostgreSQL.

### Backend runtime/deployment files

| Current path | Proposed destination |
|---|---|
| `src/mind_dm/**` | `backend/src/mind_dm/**` |
| `pyproject.toml` | `backend/pyproject.toml` (canonical backend package manifest; update source/readme/test paths) |
| `uv.lock` | `backend/uv.lock` (regenerate/validate after pyproject relocation) |
| `alembic.ini` | `backend/alembic.ini` |
| `src/mind_dm/data_platform/migrations/**` | Retain under `backend/src/mind_dm/data_platform/migrations/**` |
| `scripts/ops/run_migrations.py` | `backend/scripts/ops/run_migrations.py` |
| `scripts/ops/backup_snapshot.py`, `restore_snapshot.py`, `rollback_drill.py` | `backend/scripts/ops/` after filesystem and backup-target review |
| `Dockerfile` | `backend/Dockerfile` (update COPY paths and build context) |
| `Procfile` | `backend/Procfile` if retained; Render can use an explicit start command |
| `schemas/*.schema.json` | `backend/schemas/` if runtime validators load these files; verify references first |
| Selected runtime-only config files | `backend/configs/` only when referenced by deployed API/runtime code |
| New | `backend/README.md`, `backend/.env.example`, `backend/requirements.txt` only if chosen as the deploy dependency contract |
| New | `backend/model_artifacts/` only for an approved, versioned runtime artifact; do not copy the research artifact tree wholesale |

### Important runtime details

1. **Alembic path is relative.**  
   The current `alembic.ini` points to `src/mind_dm/data_platform/migrations`. Keeping the same package-relative layout under `backend/src/mind_dm/` allows a simple backend-local Alembic path, provided Render executes from the backend root.

2. **Migration scripts assume a working directory.**  
   `scripts/ops/run_migrations.py` defaults to `alembic.ini`. Its migration command and any Render pre-deploy command must run from `backend/` or pass an explicit backend-local config path.

3. **Backup scripts assume repository-root data paths.**  
   The current backup/restore utilities resolve the repository root and default to `data/backups`. Once the service root becomes `backend/`, this is not a safe production persistence strategy. Review and move backup output to an approved persistent/object-storage target; do not silently write sensitive backups to an ephemeral service filesystem.

4. **Runtime config vs research config must be separated.**  
   Most of the 97 root `configs/` files describe datasets, experiment protocols, model candidates, preprocessing, optimization and research tracks. The transformation pipeline references `configs/data_engineering/transformation_pipeline.yaml`. Verify which config files are actually loaded by API request paths before selecting a small backend runtime subset. Render's root-directory isolation means the backend cannot read a config file left at repository root.

5. **Current inference code does not load a serialized model file.**  
   The current `_run_parsimonious_inference()` path computes an in-process score from feature inputs and applies the pinned calibration metadata. No tracked champion `.cbm`, `.joblib`, `.pkl` or similar model payload was found in the current artifact tree. Keep training checkpoints and research artifacts outside Render. A future binary model must have a version, checksum, provenance and explicit loading contract before it is added to `backend/model_artifacts/` or external object storage.

## 5. Research, data and documentation boundaries

| Current path | Target | Reason |
|---|---|---|
| `configs/datasets/`, `configs/experiments/`, `configs/models/`, `configs/optimization/`, `configs/preprocessing/`, `configs/tasks/`, `configs/temporal/` | `research/configs/` | Research/training configuration, not automatically required by API hosting |
| Most `scripts/datasets/`, profiling, benchmark, training, optimization, preprocessing and temporal scripts | `research/scripts/` | Experiment and data-science workflows |
| `data/` | Keep at repository root, private/local/external storage boundary | Raw and processed datasets must not be copied into service deployment roots |
| `artifacts/` | Keep at repository root as research/evaluation output | Profiling figures and experiment metrics are not backend runtime assets |
| `reports/` and root `V2-Pxx_COMPLETION_REPORT.md` files | Keep outside deploy roots; optionally consolidate history later | Historical project evidence |
| `docs/`, `README.md`, `assets/readme/` | Keep at root | Project documentation and public diagrams |
| `.github/` | Keep at root | CI must test the monorepo and deploy each service independently |
| `docker-compose.yml` | Keep at root for local integrated development | It orchestrates both services and supporting local infrastructure; update build contexts after moves |

Do not move all of `configs/`, `data/` or `artifacts/` into backend merely to satisfy the Render root directory. That would mix research/training inputs with the deployed application and could expose or package data unnecessarily.

## 6. Current deployment configuration and required changes

### Existing state

- No root `render.yaml` was present at audit time.
- No `frontend/vercel.json` was present.
- `frontend/wrangler.toml` exists for Cloudflare Pages.
- Root `Dockerfile`, `Dockerfile.frontend`, `docker-compose.yml` and `Procfile` exist.
- GitHub deployment workflows currently reference Cloudflare Pages and Zoho Catalyst.
- `tests/ops/test_v2_p47_cicd_and_operations.py` explicitly asserts the old Cloudflare/Zoho files and root paths.

### Target settings

**Vercel project**
- Git repository: this MIND-DM repository
- Root Directory: `frontend`
- Framework: Vite
- Install: `npm ci`
- Build: `npm run build`
- Output: `dist`
- Environment variable: `VITE_API_BASE_URL=https://<render-service-domain>`
- SPA rewrite: send application paths to `/index.html`

**Render Web Service**
- Git repository: this MIND-DM repository
- Root Directory: `backend`
- Runtime: Python 3
- Build command: install the backend production dependency set from the backend root
- Start command: `uvicorn mind_dm.api.app:app --host 0.0.0.0 --port $PORT`
- Environment: set production `SECRET_KEY`, `DATABASE_URL`, `CORS_ORIGINS`, `ENVIRONMENT=production`, and other verified runtime variables in Render's environment settings
- Health check: use the real liveness/readiness route verified from the system router
- Migrations: use a controlled pre-deploy command only after database and migration behaviour are tested

**CORS**
- The backend currently has localhost and a placeholder application domain in its CORS defaults. Prompt 04 must make the deployed Vercel origin an explicit production environment value. Do not use wildcard origins with credentials.

### Official deployment behaviour

- Vercel Root Directory limits the project to files under the selected folder: https://vercel.com/docs/builds/configure-a-build
- Render Root Directory commands run relative to the selected folder, and files outside it are unavailable at build/runtime: https://render.com/docs/monorepo-support
- Render Blueprint `rootDir`, build and start settings: https://render.com/docs/blueprint-spec

## 7. CI, test and local-development impact map

| Current assumption | Where it exists | Required update after separation |
|---|---|---|
| `src/` is Python import root | `.github/workflows/ci.yml`, Docker, Playwright config, pytest configuration | Set Python path to `backend/src`; install package from `backend/` |
| Root `pyproject.toml` | CI, Docker, local setup and tooling | Move canonical project manifest or explicitly maintain a repository-root workspace manifest |
| `scripts/ops/` import path | `tests/ops/*`, deploy workflows, Procfile | Update imports and command paths |
| Root `alembic.ini` | migration runner, deploy workflows and ops tests | Point commands to backend-local Alembic config |
| Root `Dockerfile` assumes root build context | Docker and docker-compose | Make Dockerfile and COPY paths backend-root compatible |
| Frontend install uses `npm --prefix frontend` | CI and deployment workflows | Either keep root-based commands or run commands with working directory `frontend/`; keep lockfile path consistent |
| Cloudflare/Zoho deploy assertions | `tests/ops/test_v2_p47_cicd_and_operations.py` | Replace with Vercel/Render checks while preserving legacy migration/backup/security tests |
| Root-level test fixtures read `.github/`, `catalyst.json`, `wrangler.toml`, `Dockerfile` and `alembic.ini` | `tests/ops/test_v2_p47_cicd_and_operations.py` | Update fixture paths and split legacy-cloud assertions from new target deployment assertions |

### Required regression gates

- Python 3.11 and 3.12 test suite.
- Ruff and mypy.
- Frontend TypeScript build.
- Vitest.
- Playwright desktop and mobile suites.
- Alembic migration discovery and dry-run.
- API health endpoint.
- CORS preflight from the deployed Vercel origin.
- Frontend direct URL refresh for `/workflow` and nested patient paths.
- Build each deployment root independently with no access to parent files.

## 8. Recommended target repository tree

This is the target map after Prompts 02–04. It does not represent the current tree yet.

```text
MIND-DM/
├── README.md
├── CONTRIBUTING.md
├── .gitignore
├── .github/
│   └── workflows/
│
├── frontend/                         # Vercel Root Directory
│   ├── public/
│   ├── src/
│   │   ├── app/
│   │   │   ├── App.tsx
│   │   │   ├── routes/
│   │   │   └── navigation/
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   ├── layout/
│   │   │   ├── charts/
│   │   │   └── shared/
│   │   ├── features/
│   │   │   ├── workflow/
│   │   │   ├── patients/
│   │   │   ├── overview/
│   │   │   ├── health-timeline/
│   │   │   ├── medication-response/
│   │   │   ├── risk-prediction/
│   │   │   ├── early-warnings/
│   │   │   ├── data-quality/
│   │   │   ├── complication-risk/
│   │   │   └── care-plan/
│   │   ├── services/
│   │   │   ├── api/
│   │   │   └── inference/
│   │   ├── hooks/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── constants/
│   │   ├── styles/
│   │   └── tests/
│   ├── e2e/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── vercel.json
│   └── README.md
│
├── backend/                          # Render Root Directory
│   ├── src/
│   │   └── mind_dm/
│   ├── scripts/
│   │   └── ops/
│   ├── configs/                      # Only API/runtime-required configs
│   ├── schemas/                      # Only runtime-loaded schemas
│   ├── model_artifacts/              # Only approved serving artifacts
│   ├── migrations/                   # If migrations are kept outside package
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── .env.example
│   └── README.md
│
├── research/
│   ├── configs/
│   ├── scripts/
│   ├── experiments/
│   ├── notebooks/
│   ├── literature-review/
│   ├── ablation-studies/
│   └── papers/
│
├── data/                             # Private/local; not deployed
├── artifacts/                        # Research outputs; not deployed
├── reports/                          # Historical and generated reports
├── docs/
├── schemas/                          # Research-only schemas, if any
├── docker-compose.yml                # Local integrated development
├── render.yaml                       # Root Blueprint, rootDir: backend
└── tests/                            # Repository-wide regression checks
```

## 9. Explicitly not moving in Prompt 01

- No source code.
- No Python package.
- No frontend components or routes.
- No configuration files.
- No datasets or model files.
- No Docker, CI or deployment files.
- No legacy reports.

Prompt 01 is an audit and migration plan only. The actual move begins in Prompt 02 after this map is accepted by the implementation sequence.

## 10. Migration gates for Prompts 02–04

### Gate A — Backend root is self-contained
- Fresh build from `backend/` succeeds.
- Package imports resolve without repository-parent PYTHONPATH.
- Alembic can locate migration revisions.
- No API runtime file reads a parent-directory research config.
- Production dependency set includes API, database and migration requirements.
- No raw dataset or unapproved training artifact is packaged.

### Gate B — Frontend root is self-contained
- Fresh `npm ci` and `npm run build` from `frontend/` succeed.
- API base URL comes from `VITE_API_BASE_URL`.
- Deep links and browser refresh work on Vercel.
- No frontend import reaches outside `frontend/`.

### Gate C — Monorepo regression
- GitHub Actions paths and working directories are updated.
- Existing Python, Vitest and Playwright tests pass.
- Ops tests validate the new deployment contracts without deleting historical cloud/security checks.
- Local docker-compose still runs both services.
- Vercel and Render can build from their selected roots independently.

---

**Prompt 01 result:** The target structure and dependency boundaries are now mapped. Proceed to Prompt 02 only after reviewing this audit.