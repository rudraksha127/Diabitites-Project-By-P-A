# ADR-032: Continuous Integration, Sovereign Deployment, Observability and Automated Rollback Architecture

**Decision ID:** `D-043`  
**Date:** 2026-11-08  
**Status:** Accepted  
**Deciders:** Lead Systems Architect, DevOps/SRE Lead, Chief Information Security Officer (CISO), Chief Medical Officer (CMO)  
**Blueprint Stage:** Stage 48 of 49 (Prompt V2-P47)

---

## 1. Context and Problem Statement

Following the completion of the 666-test automated verification suite (backend pytest, vitest, and full Playwright browser E2E), MIND-DM required production-grade continuous integration, staging and production deployment automation, database migration mechanics, observability telemetry, and automated disaster recovery rollback procedures.

Crucially, the system must operate under strict non-negotiable architectural constraints:
1. **Zero AWS Footprint:** The entire architecture must reside on **Cloudflare Pages & Global Edge Network** (Frontend SPA & Edge CDN) and **Zoho Sovereign Cloud** (Zoho Catalyst AppSail & PostgreSQL in Chennai & Mumbai data centers). No AWS services, SDKs, or credentials may be used.
2. **Zero-Downtime Schema Evolution:** Outpatient consultations ($07:00\text{ to }22:00\text{ IST}$) cannot tolerate database downtime. Migrations must follow the expand/contract pattern with bidirectional rollback support.
3. **Strict RPO and RTO Targets:** System outages or corrupted releases must guarantee Recovery Point Objective (RPO) $< 5\text{ minutes}$ and Recovery Time Objective (RTO) $< 15\text{ minutes}$.
4. **Zero-PHI Observability:** Telemetry and metrics must export quantitative operational data without exposing patient names, phones, Aadhaar numbers, or clinical notes in Prometheus labels.

---

## 2. Decision Drivers

1. **Sovereign Indian Data Residency:** DPDP Act 2023 and CERT-In compliance mandate all clinical data and snapshots remain within Indian borders (Chennai Primary, Mumbai Hot-Standby).
2. **Automated Pipeline Governance:** Multi-environment promotion (Development $\to$ Staging $\to$ Production) gated by automated linting, typing, pytest, vitest, playwright, and security audits.
3. **Pre-Deploy Snapshot Guarantee:** Every production release must automatically capture an AES-256-GCM encrypted database snapshot before schema mutations are applied.
4. **Automated Canary Interception:** If post-deployment synthetic probes detect error rates $> 1\%$ or latency $> 100\text{ ms}$, automated rollback must revert migrations and restore snapshot state without human intervention.
5. **Observability Standards:** Standardized OpenMetrics / Prometheus endpoint (`/api/v1/system/metrics`) and Kubernetes/Catalyst liveness/readiness probes (`/health/live`, `/health/ready`).

---

## 3. Decision

We formalize the following sovereign CI/CD, deployment, observability, and rollback architecture:

1. **GitHub Actions Multi-Stage CI Pipeline (`.github/workflows/ci.yml`):**
   - Stage 1: `lint-and-types` (Ruff format/lint, Mypy static typing, TypeScript build).
   - Stage 2: `backend-tests` (Python 3.11 & 3.12 pytest matrix with coverage XML).
   - Stage 3: `frontend-tests` (Node.js 20 Vitest component suite).
   - Stage 4: `playwright-e2e` (Headless Chromium E2E across Desktop and Pixel 5 Mobile).
   - Stage 5: `security-sast-and-phi` (Bandit SAST and zero-PHI assertion verification).
   - Stage 6: `docker-build` (Multi-stage container build validation).
2. **Automated Sovereign Deployment Workflows:**
   - `deploy-staging.yml`: Automated preview deployment to Cloudflare Pages and Zoho Catalyst Staging.
   - `deploy-production.yml`: Gated release requiring explicit approval, pre-deploy snapshot creation, zero-downtime migration, and canary rollback protection.
3. **Cloudflare & Zoho Catalyst Infrastructure Configuration:**
   - `frontend/wrangler.toml`: Configures Cloudflare Pages SPA routing, HSTS, strict Content Security Policy, and clickjacking protection.
   - `catalyst.json` & `Dockerfile`: Defines Zoho Catalyst AppSail container specifications targeting Chennai Primary and Mumbai DR Hot-Standby, executing under non-root system user `minddm` (UID 10001).
4. **Alembic Zero-Downtime Migration Framework:**
   - Implemented `alembic.ini`, `env.py`, `001_initial_canonical_schema.py`, and `002_audit_and_quarantine_indexes.py`.
   - Migration CLI runner `scripts/ops/run_migrations.py` with `--dry-run`, `--check-pending`, `--target head`, and `--rollback`.
5. **Prometheus Telemetry & Alerting:**
   - Implemented `/api/v1/system/metrics` exposing standard Prometheus text telemetry (throughput, latency, active queues, quarantine backlog, conformal coverage ratio).
   - Authored `docs/ops/alerting_rules.yml` defining critical alerts for error rates, latency breaches, conformal coverage drops, and brute-force spikes.
6. **Backup, Restore & Canary Rollback Automation:**
   - `scripts/ops/backup_snapshot.py`: Generates AES-256-GCM encrypted snapshot archives with SHA-256 checksums and JSON manifests.
   - `scripts/ops/restore_snapshot.py`: Restores snapshots and asserts RTO $< 900\text{s}$ and RPO $< 300\text{s}$.
   - `scripts/ops/rollback_drill.py`: Executes end-to-end automated canary rollback drill demonstrating zero data loss and sub-second recovery.

---

## 4. Consequences

### Positive:
- **100% Indian Sovereign Compliance:** Full adherence to DPDP Act 2023, NMC guidelines, and CERT-In 6-hour incident protocol with zero foreign cloud data residency.
- **Fail-Safe Release Safety:** Pre-deploy snapshot and automated canary rollback guarantee that faulty releases cannot cause permanent clinical data loss or prolonged downtime.
- **Auditable Quality Gates:** Every pull request and release is deterministically verified across 620 pytest, 37 vitest, and 9 Playwright E2E tests before touching servers.
- **Zero-PHI Telemetry:** Standard Prometheus monitoring operates without risking patient data exposure in operational logs or dashboards.

### Trade-offs & Mitigations:
- **Expand/Contract Discipline:** Requires engineering teams to break breaking database changes into two distinct releases (Expand in Release N, Contract in Release N+1). Mitigated by automated migration dry-run checks in CI.
- **Local Testing Prerequisite:** Running full Playwright browser tests in CI requires Chromium installation. Handled seamlessly in GitHub Actions via `npx playwright install --with-deps chromium`.
