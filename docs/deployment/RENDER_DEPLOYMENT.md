# Render Backend Deployment Guide

This guide walks through configuring and deploying the MIND-DM FastAPI backend on Render.

---

## 1. Quick Setup via Render Blueprint (Recommended)

Render Blueprints allow one-click declarative deployment using the `render.yaml` file located in the repository root.

1. Log in to [Render Dashboard](https://dashboard.render.com).
2. Click **New +** → **Blueprint**.
3. Connect your GitHub repository: `rudraksha127/Diabitites-Project-By-P-A`.
4. Render will detect `render.yaml` automatically.
5. Review the service definition:
   - **Service Name**: `mind-dm-backend`
   - **Service Type**: `Web Service`
   - **Environment**: `Python`
   - **Root Directory**: `backend`
   - **Build Command**: `pip install --upgrade pip setuptools wheel && pip install -e ".[api,inference]"`
   - **Start Command**: `uvicorn mind_dm.api.app:app --host 0.0.0.0 --port $PORT --workers 2`
   - **Health Check Path**: `/health/live`
6. Click **Apply**. Render will provision and launch your backend web service.

---

## 2. Manual Setup via Render Web Service Dashboard

If you prefer to configure the service manually:

1. Click **New +** → **Web Service**.
2. Select GitHub repo `rudraksha127/Diabitites-Project-By-P-A`.
3. Fill in the parameters:
   - **Name**: `mind-dm-backend`
   - **Region**: `Oregon (US West)` or nearest region
   - **Branch**: `main` (or your active release branch)
   - **Root Directory**: `backend` (CRITICAL)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install --upgrade pip setuptools wheel && pip install -e ".[api,inference]"`
   - **Start Command**: `uvicorn mind_dm.api.app:app --host 0.0.0.0 --port $PORT --workers 2`
   - **Plan**: `Free` or `Starter` ($7/month)
4. Under **Advanced**:
   - **Health Check Path**: `/health/live`
   - **Auto-Deploy**: `Yes`
5. Add **Environment Variables**:
   - `PYTHON_VERSION`: `3.12.0`
   - `MIND_DM_ENV`: `production`
   - `CORS_ORIGINS`: `https://*.vercel.app,http://localhost:5173,http://localhost:3000`
   - `LOG_LEVEL`: `INFO`
   - `AUTH_ENABLED`: `false` (set to `true` when enabling JWT token auth)
   - `JWT_SECRET_KEY`: Generate a random 64-character secret
   - `CDS_DISCLAIMER_ENFORCED`: `true`
6. Click **Create Web Service**.

---

## 3. Render Health Check & Startup Architecture

Render sends periodic HTTP requests to your service to determine instance health and zero-downtime cutover:

- **Liveness Probe**: `GET /health/live`
  - Returns `{"status": "alive"}` immediately once Uvicorn accepts TCP connections.
- **Readiness Probe**: `GET /health/ready`
  - Returns `{"status": "ready", "database": "connected"}` verifying DB and model registry accessibility.
- **Model Telemetry Probe**: `GET /api/v2/model/info`
  - Returns model architecture (`parsimonious_inference_engine_v2`), calibration constants ($T=0.849$), and regulatory classification.

---

## 4. Handling Render Free-Tier Cold Starts

On Render's Free tier, services spin down after 15 minutes of inactivity. When a new request arrives, a cold start takes ~30–50 seconds:

- **Optimized Model Loading**: MIND-DM uses in-process, pure mathematical calibrated risk evaluation ($T=0.849$, 36-feature vector analysis) during warm boot. The service boots in < 1.2 seconds once Python initializes.
- **Keep-Alive Cron**: You can configure a free uptime monitoring ping (e.g. UptimeRobot or Cron-job.org) targeting `https://mind-dm-backend.onrender.com/health/live` every 10 minutes to prevent cold spin-down.
- **Starter Plan**: Upgrading to Render's $7/mo Starter plan eliminates cold spin-downs entirely.
