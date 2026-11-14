# MIND-DM (DiaRisk AI) Production Environment & Direct Connection Guide

This guide details how the **Next.js 14 Frontend** (hosted on Vercel) and the **FastAPI Backend** (hosted on Render or Sovereign Cloud) connect directly in both production and development environments.

---

## 1. Architecture Overview

```
┌─────────────────────────────────┐                 ┌─────────────────────────────────┐
│     Next.js 14 Frontend         │                 │         FastAPI Backend         │
│     (Vercel Production)         │  REST / JSON    │        (Render Production)      │
│                                 ├────────────────►│                                 │
│  NEXT_PUBLIC_API_URL            │                 │  CORS_ORIGINS                   │
│  = https://diabitites-project-  │◄────────────────┤  = https://diabitites-project-  │
│    by-p-a.onrender.com          │   CORS Allowed  │    by-p-a.vercel.app            │
└─────────────────────────────────┘                 └─────────────────────────────────┘
```

---

## 2. Frontend Configuration (`frontend/`)

### A. Production Environment (`frontend/.env.production`)
When deployed on Vercel, Next.js automatically loads `.env.production` during the build phase:

```bash
# Public API URL pointing to the live backend
NEXT_PUBLIC_API_URL=https://diabitites-project-by-p-a.onrender.com

# Metadata & Compliance
NEXT_PUBLIC_APP_ENV=production
NEXT_PUBLIC_APP_NAME=DiaRisk AI (MIND-DM)
NEXT_PUBLIC_APP_VERSION=2.1.0
NEXT_PUBLIC_REGULATORY_DISCLAIMER="Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device."
```

### B. Local Development (`frontend/.env.local`)
For local development, Next.js connects to the local FastAPI instance on port 8000:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_ENV=development
NEXT_PUBLIC_APP_NAME=DiaRisk AI (MIND-DM) [Local Dev]
```

---

## 3. Backend Configuration (`backend/`)

### A. Production Environment (`backend/.env.production`)
When running backend on Render, Railway, or VPS:

```bash
# Environment & Deployment Configuration Resolver
ENVIRONMENT=production
# Note: MIND_DM_ENV is also accepted as an alias by the Pydantic Settings resolver.
DEBUG=false
LOG_LEVEL=INFO
AUTH_ENABLED=true

# Network Binding
HOST=0.0.0.0
PORT=10000

# CORS Allowed Origins (Supports comma-separated or JSON array)
CORS_ORIGINS=https://diabitites-project-by-p-a.vercel.app,https://diabitites-project-by-p-a-*.vercel.app,https://*.vercel.app,http://localhost:3000,http://localhost:5173

# Cryptographic Security
SECRET_KEY=mind-dm-clinical-cds-prod-secure-key-2026-regulatory-compliant-min32
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Data Platform & Durable Persistent Disk Storage
# Render Blueprint mounts persistent disk `mind-dm-data` at /data
DATABASE_URL=sqlite:////data/mind_dm_prod.db
CLOUD_REGION=Cloudflare Edge & Zoho Cloud (India Data Centers)

# Security Architecture Contract:
# 1. Protected clinical records (/api/v1/patients/*, /api/v1/clinical/*, /api/v1/admin/*)
#    independently enforce cryptographic JWT token verification via get_current_user and require_roles.
#    Unauthenticated requests CANNOT retrieve protected clinical records.
# 2. De-identified research cohorts (/api/v1/datasets/*) serve intentionally public research datasets
#    (Shanghai T1D/T2D CGM, UCI 130-Hospitals, Synth India T2D) for clinical CDS and model benchmarking.

# Non-Device CDS Statutory Regulatory Declaration
NON_DEVICE_CDS_DISCLAIMER="Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device under US FDA 520(o) and CDSCO Medical Device Rules 2017."
IS_DIAGNOSTIC=false
```

### B. Local Development (`backend/.env`)
For running FastAPI locally:

```bash
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=DEBUG
HOST=127.0.0.1
PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://diabitites-project-by-p-a.vercel.app
SECRET_KEY=insecure-dev-secret-key-change-in-production-min32chars
DATABASE_URL=sqlite:///data/canonical/mind_dm_dev.db
```

---

## 4. How the Frontend Connects to the Backend

The client-side dataset service ([realDatasetService.ts](file:///frontend/src/lib/realDatasetService.ts)) connects using:
```typescript
const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL || '';

// 1. Live Global Stats (All 4 Cohorts: 76,630 Patients / 409,576 Records)
fetch(`${BACKEND_URL}/api/v1/datasets/stats/global`);

// 2. Patient Roster with Real-time Filters
fetch(`${BACKEND_URL}/api/v1/datasets/patients?cohort=SHANGHAI_T2DM&risk=High`);

// 3. Complete Longitudinal Patient Dossier & Telemetry
fetch(`${BACKEND_URL}/api/v1/datasets/patients/P-1001`);
```

If the backend server is starting up or temporarily offline, the frontend seamlessly uses its pre-cached real showcase dataset without throwing white-screen errors.

---

## 5. Setting Custom URLs in Vercel & Render Dashboards

- **If your Render backend URL changes:**
  1. Open your **Vercel Dashboard** -> Go to **Settings** -> **Environment Variables**.
  2. Add/edit:
     - **Key:** `NEXT_PUBLIC_API_URL`
     - **Value:** `https://your-custom-backend-url.onrender.com` (no trailing slash)
  3. Redeploy.

- **In your Render Dashboard:**
  1. Go to **Environment**.
  2. Ensure `CORS_ORIGINS` includes your Vercel domain:
     - `https://diabitites-project-by-p-a.vercel.app,https://*.vercel.app`
