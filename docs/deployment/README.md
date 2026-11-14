# MIND-DM Production Deployment Architecture & Migration Workstream

This document provides the high-level architecture, deployment topology, and operational model for deploying **MIND-DM (Medication-Aware Longitudinal Diabetes Management)** into production.

---

## 1. Prompt Migration Workstream

| Prompt | Scope | Status | Deliverables |
|---|---|---|---|
| **01 — Audit & Blueprint** | Comprehensive repository inventory, matrix & deployment blueprint | **COMPLETED** | [Repository audit and migration map](PROMPT_01_REPOSITORY_AUDIT_AND_MIGRATION_MAP.md) |
| **02 — Backend Separation** | Decouple Python backend into self-contained `backend/` root (Render-ready) | **COMPLETED** | `backend/src/mind_dm/`, `backend/pyproject.toml`, `backend/Dockerfile` |
| **03 — Frontend Separation** | Restructure React SPA into self-contained `frontend/` root (Vercel-ready) | **COMPLETED** | `frontend/src/features/`, 8-section patient workspace, `frontend/vercel.json` |
| **04 — Deployment Readiness** | Vercel & Render configs, environment variables, CORS, CI/CD workflows | **COMPLETED** | `render.yaml`, `.github/workflows/`, `docs/deployment/` suite |

---

## 2. Monorepo & Deployment Topology

MIND-DM operates as a coordinated monorepo with **two completely independent deployment roots**:

```text
┌─────────────────────────────────────────────────────────────┐
│                       GitHub Monorepo                       │
│        https://github.com/rudraksha127/Diabitites-Project-By-P-A        │
└───────────────┬─────────────────────────────┬───────────────┘
                │                             │
    Root: frontend/               Root: backend/
                │                             │
                ▼                             ▼
┌──────────────────────────────┐ ┌─────────────────────────────┐
│            Vercel            │ │           Render            │
│  (Edge Global CDN / SPA)     │ │   (Python / FastAPI PaaS)   │
│                              │ │                             │
│ • Framework: Vite + React 18 │ │ • Runtime: Python 3.12      │
│ • Build: `npm run build`     │ │ • Server: Uvicorn ASGI      │
│ • Output: `dist/`            │ │ • Port: $PORT (10000)       │
│ • Security: vercel.json      │ │ • Root Dir: backend/        │
│ • Env: VITE_API_BASE_URL     │ │ • Blueprint: render.yaml    │
└───────────────┬──────────────┘ └──────────────┬──────────────┘
                │                               │
                │    HTTPS / JSON REST API      │
                └───────────────────────────────┘
```

### Key Architectural Boundaries

1. **Independent Build Isolation**:
   - Vercel builds only `frontend/` using Node 20. It has no Python dependencies and requires no access to research datasets or models.
   - Render builds only `backend/` using Python 3.12. It has no Node.js dependencies and requires no frontend code.
2. **Environment-Driven Connectivity**:
   - The frontend communicates with the backend via `VITE_API_BASE_URL` (configured in Vercel project environment settings).
   - In local development, `VITE_API_BASE_URL` falls back seamlessly to `http://localhost:8000`.
3. **CORS Security Invariants**:
   - The backend restricts allowed origins via `CORS_ORIGINS`. In production, this includes `https://*.vercel.app` and custom production domains.
4. **Statutory CDS Compliance**:
   - Both frontend views and backend API responses enforce statutory **Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017)** notices and disclaimers.

---

## 3. Production Deployment Guides

- [Vercel Deployment Guide](VERCEL_DEPLOYMENT.md)
- [Render Deployment Guide](RENDER_DEPLOYMENT.md)
- [Environment Variables Master Reference](ENVIRONMENT_VARIABLES.md)
- [CI/CD Automation & GitHub Workflows](CI_CD.md)
- [Production Verification Checklist](PRODUCTION_CHECKLIST.md)
- [Troubleshooting & Diagnostics](TROUBLESHOOTING.md)
