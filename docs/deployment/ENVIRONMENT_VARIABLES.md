# Master Environment Variables Reference

This document catalogs all environment variables used by the MIND-DM Frontend and Backend applications.

---

## 1. Backend Service Environment Variables (`backend/`)

| Variable Name | Required | Default Value | Description |
|---|---|---|---|
| `MIND_DM_ENV` | Yes | `production` | Deployment stage: `production`, `staging`, `development`, or `testing`. |
| `PORT` | Auto | `10000` | Port on which Uvicorn listens. Automatically injected by Render as `$PORT`. |
| `PYTHON_VERSION` | Yes | `3.12.0` | Target Python runtime version for Render. |
| `DATABASE_URL` | No | `sqlite:////tmp/mind_dm_prod.db` | SQLAlchemy DB connection URI. For PostgreSQL: `postgresql+asyncpg://user:pass@host:5432/db`. |
| `CORS_ORIGINS` | Yes | `https://*.vercel.app,http://localhost:5173` | Comma-separated list of allowed origin URLs or wildcard patterns for browser cross-origin requests. |
| `LOG_LEVEL` | No | `INFO` | Logging verbosity: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. |
| `AUTH_ENABLED` | No | `false` | When `false`, allows open public demo access without Bearer token headers. |
| `JWT_SECRET_KEY` | If auth on | Auto-generated | 64-character cryptographic key used to sign and verify HMAC-SHA256 JWT tokens. |
| `JWT_ALGORITHM` | No | `HS256` | JWT signature algorithm. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `15` | Access token lifespan before refresh is required. |
| `CDS_DISCLAIMER_ENFORCED` | Yes | `true` | Enforces regulatory CDS disclaimer headers on all responses (US FDA 520(o) / CDSCO MDR 2017). |

---

## 2. Frontend Application Environment Variables (`frontend/`)

All Vite frontend environment variables must begin with `VITE_` to be embedded at build time.

| Variable Name | Required | Default Value | Description |
|---|---|---|---|
| `VITE_API_BASE_URL` | Yes | `http://localhost:8000` | Full HTTPS URL of the deployed Render backend API (e.g. `https://mind-dm-backend.onrender.com`). |
| `VITE_APP_ENV` | No | `production` | Environment indicator: `production` or `development`. |
| `VITE_DEFAULT_TENANT_ID` | No | `org-apollo-delhi` | Default multi-tenant clinical identifier used in headers. |
| `VITE_ENABLE_ANALYTICS` | No | `false` | Toggles client-side telemetry. |

---

## 3. Secret Management Best Practices

1. **Never commit `.env` files**: All local environment secrets belong in `.env`, which is strictly ignored by `.gitignore`.
2. **Use Platform Secret Stores**:
   - Vercel: Project Settings → **Environment Variables** (set for Production, Preview, Development).
   - Render: Dashboard → Service → **Environment** → **Secret Files / Environment Variables**.
3. **No Hardcoded API Keys**: Even in demo mock data, all secrets are read through runtime environment configuration.
