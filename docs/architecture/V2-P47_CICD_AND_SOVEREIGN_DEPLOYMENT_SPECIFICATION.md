# MIND-DM Architecture Specification: CI/CD, Sovereign Deployment & Observability

**Document Identifier:** `ARCH-CICD-01`  
**Stage:** `V2-P47`  
**Version:** 1.0  
**Target:** Continuous Integration, Automated Sovereign Deployment, Telemetry & Rollback  
**Infrastructure:** Cloudflare Pages & Global Edge + Zoho Sovereign Cloud (Chennai & Mumbai)  
**Status:** Approved for Implementation

---

## 1. Pipeline Architecture & Gated Verification Flow

The CI/CD pipeline implements strict multi-stage quality gates before code can reach staging or production environments:

```
               [Developer Commit / Pull Request]
                               │
                               ▼
+─────────────────────────────────────────────────────────────+
|                    CONTINUOUS INTEGRATION (CI)              |
|                                                             |
|  [Stage 1: Lint & Typing] ──▶ Ruff check, format, mypy     |
|             │                                               |
|             ▼                                               |
|  [Stage 2: Backend Pytest] ──▶ 620 tests (3.11 & 3.12)      |
|             │                                               |
|             ▼                                               |
|  [Stage 3: Frontend Vitest] ──▶ 37 component tests + Build  |
|             │                                               |
|             ▼                                               |
|  [Stage 4: Playwright E2E] ──▶ 9 full headless Chrome tests |
|             │                  (Desktop & Mobile Pixel 5)   |
|             ▼                                               |
|  [Stage 5: SAST & Zero-PHI] ──▶ Bandit scanner + PHI audit  |
|             │                                               |
|             ▼                                               |
|  [Stage 6: Container Build] ──▶ Multi-stage Docker build    |
+──────────────────────────────┬──────────────────────────────+
                               │
                Pull Request Merge to 'develop' / 'main'
                               │
                               ▼
+─────────────────────────────────────────────────────────────+
|                   STAGING DEPLOYMENT PIPELINE               |
|                                                             |
|  • Cloudflare Pages Preview Deployment                      |
|  • Alembic Zero-Downtime Migration Dry-Run & Upgrade        |
|  • Zoho Catalyst AppSail Staging Container Deployment       |
|  • Synthetic Smoke Probes (/health/ready)                   |
+──────────────────────────────┬──────────────────────────────+
                               │
                Production Release Tag ('v*')
             + Mandatory Human SRE Gate Approval
                               │
                               ▼
+─────────────────────────────────────────────────────────────+
|                 PRODUCTION SOVEREIGN DEPLOYMENT             |
|                                                             |
|  1. Pre-Deploy Encrypted Snapshot (AES-256-GCM / RPO < 5m)  |
|  2. Database Migration Expand Phase (Zero-Downtime)         |
|  3. Zoho Catalyst AppSail Release (Chennai Primary DC)      |
|  4. Cloudflare Pages Production Edge CDN Publication        |
|  5. Canary Health Probe & Non-Device CDS Assertion          |
|  6. AUTOMATED ROLLBACK GUARD: Intercepts failure & reverts  |
+─────────────────────────────────────────────────────────────+
```

---

## 2. Infrastructure Configurations

### 1. Cloudflare Pages (`frontend/wrangler.toml`):
- Single-Page Application (SPA) routing with fallback to `index.html`.
- Strict edge security headers:
  - `Strict-Transport-Security`: `max-age=31536000; includeSubDomains; preload`
  - `Content-Security-Policy`: Disallows unauthorized third-party scripts.
  - `X-Frame-Options`: `DENY`
  - `Permissions-Policy`: Disallows camera, mic, geolocation, payment.

### 2. Zoho Catalyst AppSail Container (`catalyst.json` & `Dockerfile`):
- Minimal multi-stage container base (`python:3.12-slim`).
- Strict non-root execution (`USER minddm`, UID 10001).
- Healthcheck: probes `/health/live` every 30 seconds.
- Sovereign Data Centers: Primary Chennai (`IN-SOUTH`), Disaster Recovery Hot-Standby Mumbai (`IN-WEST`).

### 3. Database Migration Framework (`alembic.ini` & `scripts/ops/run_migrations.py`):
- Expand/Contract pattern guarantees backward-compatibility with active containers.
- Bidirectional support: every upgrade is paired with tested downgrade.
- Dry-run validation generates SQL without database mutations.

---

## 3. Observability & Telemetry Architecture

### Prometheus Scraping & Metrics Architecture:
- Scrape target: `/api/v1/system/metrics` (interval: 15 seconds).
- Metrics exposed: HTTP throughput, latency quantiles, review queue count, quarantine backlog, conformal coverage ratio, rate limit rejects.
- Zero-PHI Guarantee: No patient identifiers or sensitive text are ever exposed in metric labels.

### Alerting Topology:
- Critical alerts: `HighHttpErrorRate` (> 1%), `ConformalCoverageDegradation` (< 90%).
- Warning alerts: `HighApiLatencyBreach` (p95 > 100ms), `QuarantineBacklogSpike` (> 50 items), `RateLimitBruteForceSurge`.

---

## 4. Automated Canary Rollback Architecture

If synthetic health probes or canary metrics breach SLOs during a release:
1. `rollback_drill.py` intercepts the failure within 180 seconds.
2. Triggers database migration rollback via `run_migrations.py --rollback`.
3. Restores pre-deployment encrypted snapshot state verified by SHA-256 checksum.
4. Switches Cloudflare Pages and Zoho Catalyst traffic back to the prior stable release ID.
5. Confirms zero data loss and verifies RTO < 15 minutes and RPO < 5 minutes.
