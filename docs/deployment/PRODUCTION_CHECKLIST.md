# Production Deployment Verification Checklist

Use this checklist before and after deploying MIND-DM to production.

---

## 1. Pre-Deployment Verification (Local / CI)

- [ ] **Git Working Tree**:
  - [ ] Branch is clean with no unstaged modifications.
  - [ ] All commits follow conventional commit standards (`feat:`, `fix:`, `refactor:`).
- [ ] **Backend Verification**:
  - [ ] Editable install succeeds: `pip install -e backend/`
  - [ ] Backend test suite passes: `pytest backend/tests/api backend/tests/clinical backend/tests/inference -q`
  - [ ] App boot check succeeds: `python -c "from mind_dm.api.app import app; print(len(app.routes))"`
  - [ ] Liveness probe returns `200 OK`: `GET /health/live`
  - [ ] Model info probe returns `200 OK`: `GET /api/v2/model/info`
- [ ] **Frontend Verification**:
  - [ ] Dependencies clean: `npm --prefix frontend ci`
  - [ ] Vitest test suite passes (43/43 tests): `npm --prefix frontend test -- --run`
  - [ ] TypeScript check & production build succeed: `npm --prefix frontend run build`
  - [ ] `frontend/dist/index.html` and assets exist.

---

## 2. Render Deployment Verification (Backend)

- [ ] Web Service status is **Live**.
- [ ] Render Root Directory is configured to `backend`.
- [ ] Build logs confirm successful installation:
  - `Successfully installed mind-dm-2.0.0`
- [ ] Server log shows:
  - `INFO: Started server process`
  - `INFO: Uvicorn running on http://0.0.0.0:10000`
- [ ] Probe Live Endpoints:
  - `curl -I https://<your-render-app>.onrender.com/health/live` → `HTTP/1.1 200 OK`
  - `curl -s https://<your-render-app>.onrender.com/api/v2/model/info | jq .` → Valid JSON with model details.
- [ ] Verify CORS headers include your Vercel URL.

---

## 3. Vercel Deployment Verification (Frontend)

- [ ] Deployment status is **Ready** (Green).
- [ ] Root Directory is configured to `frontend`.
- [ ] Environment variable `VITE_API_BASE_URL` is set to the Render backend URL.
- [ ] Build logs confirm:
  - `✓ built in ~7s`
- [ ] Navigate to the production URL:
  - [ ] DiaRisk AI dashboard loads immediately without white screen.
  - [ ] Switch patients using the patient ribbon (Mr. Rajesh Kumar, Sunita Patel, Vikram Verma).
  - [ ] Click "Analyze & Calculate Escalate Risk" and confirm risk progression cards update.
  - [ ] Verify `/workflow` loads the 8-Stage Research & ML Pipeline.
  - [ ] Verify `/patients` loads the 8-Section Patient Workspace.
  - [ ] Open Browser DevTools Network tab: confirm zero CORS errors.

---

## 4. Regulatory & Clinical Decision Support Audit

- [ ] All views display the required Non-Device CDS statutory notice:
  > *"Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017). Registered Medical Practitioner retains final clinical judgment."*
- [ ] Model endpoints return `is_diagnostic: false`.
- [ ] Zero PHI leaks in client console logs or network telemetry.
