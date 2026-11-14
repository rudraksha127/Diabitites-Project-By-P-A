# MIND-DM — Production Clinical Backend Service

> **Statutory Notice & Governance Declaration:**  
> MIND-DM is an enterprise longitudinal diabetes clinical intelligence and decision support platform.  
> It is certified as a **Non-Device Clinical Decision Support System** under US FDA Section 520(o) and India CDSCO Medical Device Rules 2017 (`is_diagnostic: false`).  
> Predictions provide observational statistical guidance to licensed registered medical practitioners and never substitute for independent clinical judgment.

---

## 1. Overview & Architecture

The `backend/` directory is an independent, self-contained Python FastAPI service deployable directly to **Render**, Sovereign Indian Cloud nodes, or standard container runtimes.

### Core Capabilities
- **RESTful CDS API:** 20+ clinical endpoints across patient registry, longitudinal timelines, medication ledgers, and early warning risk indicators.
- **In-Process Calibrated Inference:** Temperature-scaled parsimonious model inference ($T = 0.849$, sub-5ms SLA) with observational TreeSHAP feature attribution.
- **Zero-PHI Shadow Mode:** Salted HMAC-SHA256 pseudonymization for background clinical concordance auditing.
- **ABDM & FHIR Interoperability:** Milestone 1 (ABHA Verification), Milestone 2 (HIP Discovery), and Milestone 3 (Health Information Exchange) with FHIR R4 Bundle validation.
- **Defensive Security:** JWT authentication, role-based access control (RBAC), emergency break-glass audit ledger, and sliding-window rate limiting.

---

## 2. Directory Structure

```text
backend/
├── alembic.ini             # Alembic migration configuration relative to backend/
├── Dockerfile              # Multi-stage production container build
├── Procfile                # Render process declarations (web & release)
├── pyproject.toml          # Independent package metadata and dependency definitions
├── requirements.txt        # Pinned runtime dependencies for fast deployment
├── README.md               # Backend technical and operational documentation
├── .env.example            # Environment template for local & staging runs
├── scripts/
│   └── ops/                # Migration and operational maintenance scripts
│       └── run_migrations.py
├── src/
│   └── mind_dm/            # Authoritative Python package namespace
│       ├── api/            # FastAPI app factory, routes, errors, middleware
│       ├── clinical/       # Clinical consultation service & review queue
│       ├── core/           # Settings, logging, and security models
│       ├── data/           # Schemas, ingestion adapters, normalization
│       ├── data_platform/  # Database engine and Alembic migration versions
│       ├── evaluation/     # Conformal prediction & data sufficiency engine
│       ├── explainability/ # Observational attribution & non-causal linting
│       ├── inference/      # Inference gateway & shadow-mode audit ledger
│       ├── interop/        # ABDM M1/M2/M3 bridges and FHIR converters
│       ├── medications/    # ATC classifications & drug interaction matrix
│       ├── registry/       # Patient registry service
│       ├── security/       # JWT auth, rate limiter, PHI sanitizer
│       └── utils/          # Reproducibility and cryptographic helpers
└── tests/                  # Backend pytest test suite (131 test files)
```

---

## 3. ASGI Application Entry Point

The application provides an ASGI singleton instance and an application factory in `mind_dm.api.app`:

```python
# ASGI Module Reference:
mind_dm.api.app:app

# Or via Application Factory:
mind_dm.api.app:create_app --factory
```

---

## 4. Local Installation & Development

### Prerequisites
- Python `3.11` or `3.12`
- PostgreSQL `16` (optional for in-memory mock mode, required for full database features)

### Setup Virtual Environment
```bash
cd backend
python -m venv .venv
source .venv/bin/activate    # On Windows: .venv\Scripts\activate
```

### Install Dependencies
```bash
# Production API dependencies:
pip install -r requirements.txt

# Or editable install with development & testing extras:
pip install -e ".[dev,api]"
```

### Run Locally
```bash
uvicorn mind_dm.api.app:app --host 0.0.0.0 --port 8000 --reload
```
Interactive API documentation will be available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health Probe: `http://localhost:8000/health`

---

## 5. Environment Variables Configuration

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `ENVIRONMENT` | string | `development` | Deployment tier: `development`, `test`, `staging`, `production`. |
| `PORT` | integer | `8000` | HTTP port. Automatically overridden by Render. |
| `SECRET_KEY` | string | `[dev-placeholder]` | Minimum 32-character cryptographic key. Enforced in production. |
| `DATABASE_URL` | string | `postgresql://...` | Connection URI for PostgreSQL 16 database. |
| `CORS_ORIGINS` | JSON list | `["http://localhost:5173", ...]` | Allowed client origins (e.g. Vercel frontend URL). |
| `LOG_LEVEL` | string | `INFO` | Logging verbosity: `DEBUG`, `INFO`, `WARNING`, `ERROR`. |
| `NON_DEVICE_CDS_DISCLAIMER`| string | `[Statutory Text]` | Permanent non-device CDS disclosure banner. |

---

## 6. Database Migrations (Alembic)

Database migrations use a zero-downtime expand/contract pattern.

```bash
# Run all pending migrations:
alembic upgrade head

# Or using the operational runner:
python scripts/ops/run_migrations.py --target head

# Check current revision:
alembic current
```

---

## 7. Running the Test Suite

All tests are located in `backend/tests/`:

```bash
# Run full backend test suite:
pytest tests/ -v

# Run fast unit and API tests:
pytest tests/api tests/clinical tests/inference -q

# Run with test coverage:
pytest --cov=mind_dm --cov-report=term-missing
```

---

## 8. Render Deployment Instructions

### Deployment Settings in Render Dashboard:
1. **Service Type:** Web Service
2. **Repository:** `https://github.com/rudraksha127/Diabitites-Project-By-P-A`
3. **Branch:** `main`
4. **Root Directory:** `backend`
5. **Runtime:** Python 3 (or Docker)
6. **Build Command:**
   ```bash
   pip install --upgrade pip setuptools wheel && pip install -r requirements.txt && pip install -e .
   ```
7. **Start Command:**
   ```bash
   uvicorn mind_dm.api.app:app --host 0.0.0.0 --port $PORT --workers 2
   ```
8. **Health Check Path:** `/health/live`
9. **Pre-Deploy Command (Release Phase):**
   ```bash
   python scripts/ops/run_migrations.py --target head
   ```

### Render Environment Variables:
- `ENVIRONMENT=production`
- `SECRET_KEY=<generate-32-char-random-key>`
- `DATABASE_URL=<your-render-postgresql-external-url>`
- `CORS_ORIGINS=["https://your-frontend.vercel.app","http://localhost:5173"]`

---

## 9. Common Troubleshooting

| Issue | Root Cause | Solution |
| :--- | :--- | :--- |
| `ModuleNotFoundError: No module named 'mind_dm'` | Backend not installed in editable mode. | Run `pip install -e .` from within `backend/`. |
| `401 Unauthorized: Invalid Token` | Request missing Bearer JWT. | Pass demo JWT or authenticate via `/api/v1/auth/login`. |
| `CORS Blocked: No 'Access-Control-Allow-Origin'` | Frontend URL missing from `CORS_ORIGINS`. | Add your Vercel URL to the `CORS_ORIGINS` environment variable. |
| `Port Binding Error` | Hardcoded port instead of `$PORT`. | Use `${PORT:-8000}` so Render's dynamic port is respected. |
