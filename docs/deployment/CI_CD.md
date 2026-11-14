# CI/CD Automation & GitHub Workflows

This document describes the continuous integration and deployment pipelines configured for MIND-DM.

---

## 1. Workflow Architecture & Path Filtering

To prevent unnecessary runs and ensure swift feedback, workflows use path filtering:

```text
Commit Pushed to GitHub
         │
         ├── Modified files match `frontend/**`?
         │         └── Trigger: .github/workflows/frontend-ci.yml
         │
         ├── Modified files match `backend/**`?
         │         └── Trigger: .github/workflows/backend-ci.yml
         │
         └── Branch is `main` or Pull Request opened?
                   └── Trigger: .github/workflows/integration-checks.yml
```

---

## 2. Workflows Reference

### A. Frontend CI (`frontend-ci.yml`)
- **Triggers**: Push or PR affecting `frontend/**`.
- **Environment**: Ubuntu Latest, Node.js 20.
- **Jobs**:
  1. `npm --prefix frontend ci` — Clean dependency installation from `package-lock.json`.
  2. `npm --prefix frontend test -- --run` — Runs all 9 Vitest suites (43 tests).
  3. `npm --prefix frontend run build` — Runs TypeScript compile (`tsc`) and Vite production bundler.
  4. Output verification: Ensures `dist/index.html` exists.

### B. Backend CI (`backend-ci.yml`)
- **Triggers**: Push or PR affecting `backend/**`.
- **Environment**: Matrix testing on Python 3.11 and Python 3.12.
- **Jobs**:
  1. `pip install -e "backend/[api,inference,dev]"` — Installs package with API and dev extras.
  2. `pytest backend/tests/api ...` — Executes pytest suites.
  3. Fast boot test: Verifies `mind_dm.api.app:app` boots cleanly without errors.

### C. Full-Stack Integration Checks (`integration-checks.yml`)
- **Triggers**: Push to `main` or pull requests targeting `main`.
- **Jobs**:
  1. Generates live OpenAPI JSON specification from FastAPI.
  2. Verifies frontend production compile against simulated backend environment variables.
  3. Checks regulatory compliance assertions (e.g. Non-Device CDS statutory notices).

---

## 3. Recommended Branch Protection Rules

In your GitHub repository settings under **Settings** → **Branches** → **Branch protection rules**:

- **Target branch**: `main`
- Require pull request before merging: **Checked**
- Require status checks to pass before merging:
  - `Frontend Vitest Suite & Production Vite Build`
  - `Backend Pytest Suite (Python 3.12)`
  - `API Contract & Deployment Readiness Verification`
- Require branches to be up to date before merging: **Checked**
