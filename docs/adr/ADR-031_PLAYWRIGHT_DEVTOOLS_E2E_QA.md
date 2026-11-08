# ADR-031: Playwright Browser Test Automation & DevTools Diagnostics Architecture

**Decision ID:** `D-042`  
**Date:** 2026-11-08  
**Status:** Accepted  
**Deciders:** Core Engineering Team, QA Automation Lead, Clinical Safety Architect  
**Blueprint Stage:** Stage 47 of 49 (Prompt V2-P46)  

---

## 1. Context and Problem Statement

MIND-DM previously achieved 620 passing Python pytest tests (unit, integration, and security) and 37 Vitest React component tests. However, critical clinical invariants require verification directly within a real browser rendering engine:
- User interaction flows across multiple application views (queue triage, 30s pre-visit summary modal, clinical review disposition submission).
- Client-side enforcement of the non-causal language contract (disabling submission on causal phrasing).
- Real-time responsive layout and touch interactions under mobile viewports (Patient PWA on Google Pixel 5).
- End-to-end API integration between frontend client and sovereign FastAPI backend without mock testclients.

A zero-friction, robust end-to-end testing pipeline was required that runs reliably in CI/CD and on Windows workstations without downloading bulky, fragile external browser binaries.

---

## 2. Decision Drivers

1. **Deterministic Execution:** Test results must be 100% reproducible with zero flaky locator timeouts or strict-mode collisions.
2. **Local Browser Utilization:** Avoid network resets and multi-hundred-megabyte downloads by utilizing the host environment's existing Google Chrome installation.
3. **Dual-Server Lifecycle Management:** Playwright must automatically spin up and tear down both the backend FastAPI server and the frontend Vite preview server.
4. **Evidence Capture:** Screenshots, network traces, and JSON reports must be automatically archived for clinical audit readiness.
5. **Architectural Alignment:** Maintain zero AWS footprint (Cloudflare Pages + Zoho Sovereign Cloud topology).

---

## 3. Decision

We adopt `@playwright/test` as the official browser automation framework for MIND-DM with the following architectural choices:

1. **Host-Provided Chrome Channel:** Configured `channel: 'chrome'` in `frontend/playwright.config.ts`, directly launching the local Google Chrome binary (`156.0.8078.80`) on Windows, completely bypassing binary downloads.
2. **Dual `webServer` Block:** Playwright manages:
   - Python FastAPI Uvicorn on `http://127.0.0.1:8000` with `--app-dir src`.
   - Frontend Vite preview on `http://127.0.0.1:4173` with proxy forwarding `/api` and `/health`.
3. **Role-Based Demo Authorization:** Configured `DEFAULT_DEMO_CLINICIAN_TOKEN` in `MindDmApiClient`, providing signed JWT authentication with `ROLE_CLINICIAN_RMP` permissions for all browser-originated API requests.
4. **Scoped Locators & Test IDs:** Replaced ambiguous text selectors with explicit `data-testid` attributes and scoped container queries to ensure strict-mode compliance.
5. **Multi-Viewport Projects:**
   - `Desktop-Chrome` (1280 x 800) for all 8 clinical workstation suites.
   - `Mobile-Chrome-Patient-Portal` (Pixel 5, 393 x 851) for the patient companion PWA.

---

## 4. Consequences

### Positive:
- **Comprehensive E2E Coverage:** All 8 major clinical views, 4 modal workflows, and mobile PWA interactions validated end-to-end in 13.6 seconds.
- **Fast Feedback Loop:** Sub-second execution for individual test suites.
- **Zero Binary Download Overhead:** Eliminates external CDN network resets during setup.
- **Audit-Ready Evidence:** 8 high-resolution screenshots and detailed trace files captured in `frontend/e2e-results/`.

### Neutral:
- Vitest configuration in `frontend/vite.config.ts` was updated with `include: ['src/**/*.{test,spec}.{ts,tsx}']` and `exclude: ['**/e2e/**', '**/e2e-results/**']` to keep Vitest focused on unit tests while Playwright handles E2E.
