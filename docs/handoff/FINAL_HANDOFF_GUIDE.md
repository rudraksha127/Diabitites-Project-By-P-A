# MIND-DM — Master Product & Research Handoff Guide

**Document Identifier:** `HANDOFF-GUIDE-01`  
**Version:** 2.0 (Authoritative Release Baseline)  
**System Name:** MIND-DM — Medication-Aware Longitudinal Diabetes Management System  
**Product Class:** Clinician-Facing Longitudinal Clinical Intelligence & Decision Support Platform  
**Target Domain:** Adult Type 2 Diabetes Mellitus (T2DM) Outpatient Follow-up (India-First B2B)  
**Release Tier:** Controlled Clinical Shadow-Mode Pilot Launch (`v2.0.0`)  
**Statutory Classification:** Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO Medical Device Rules 2017)  
**Hosting Architecture:** Cloudflare Pages & Global Edge CDN + Zoho Sovereign Cloud (Chennai & Mumbai). 100% Decoupled from AWS.

---

## 1. Executive Summary & Clinical Context

India faces an unprecedented diabetes epidemic encompassing over **101 million diagnosed individuals** and an additional **136 million with pre-diabetes**. In high-volume Indian outpatient clinics, typical specialist consultations last under 5 minutes, yet doctors are presented with fragmented paper records, unstandardized lab slips, and unknown medication adherence.

**MIND-DM** directly solves these structural bottlenecks:
1. **30-Second Pre-Consultation Glance:** Consolidates multi-year longitudinal electronic health records into an instant trajectory summary with interactive SVG charts.
2. **5-Tier Medication Semantic Hierarchy:** Eliminates the fatal assumption that an issued prescription equals actual ingestion (`1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, `5_VERIFIED_INGESTION`).
3. **Certified Laboratory Provenance:** 1-click drilldown into raw lab values, units, and SHA-256 PDF hashes from diagnostic networks (e.g. Dr. Lal PathLabs).
4. **Calibrated, Non-Alarmist Clinical Decision Support:** In-process research champion (`v2.0-parsimonious-catboost-trial01`) with validation temperature scaling ($T=0.849, ECE=0.0245$) and split conformal prediction bounds ($\ge 90\%$ coverage).
5. **India Sovereign Hosting & DPDP Act 2023 Compliance:** Hosted on Cloudflare Pages and Zoho Sovereign Cloud in Chennai and Mumbai. Implements **Two-Phase Cryptographic Dissociation** harmonizing DPDP Act Section 12 erasure with NMC 3-year medical record retention rules.

---

## 2. System Architecture & Component Map

```
MIND-DM REPOSITORY ROOT
├── .github/workflows/          # Continuous Integration & Gated Deployments (CI/CD)
│   ├── ci.yml                  # Multi-job quality gate (lint, mypy, pytest, vitest, playwright, SAST)
│   ├── deploy-staging.yml      # Automated preview deployment to Cloudflare Pages & Zoho Staging
│   └── deploy-production.yml   # Production gated deployment with pre-deploy snapshot & rollback guard
├── src/mind_dm/                # Backend Modular Monolith (FastAPI / Python 3.12)
│   ├── api/                    # REST API routes (auth, clinical, inference, interop, registry, system)
│   ├── clinical/               # Outpatient triage review queue, 30s summary, and 4-state disposition
│   ├── inference/              # In-process champion model serving, temperature calibration, fallback
│   ├── interop/                # NRCeS NDHM FHIR R4 profile mapper and ABDM M1-M3 simulation gateway
│   ├── medications/            # 5-tier evidence taxonomy, import wizard, and quarantine queue
│   ├── patient_portal/         # Patient self-reported SMBG vitals and DPDP consent manager
│   ├── registry/               # Patient master intake, phone hashing, and duplicate candidate merge
│   ├── security/               # 6-role RBAC, anti-IDOR RLS, deep PHI redaction, and sovereign DR
│   └── data_platform/          # Canonical schemas, 4-tier timestamps, and Alembic migrations
├── frontend/                   # React 19 Frontend Single Page Application & PWA
│   ├── src/components/         # Accessible Tailwind tokens (dashboard, patient, medication, portal)
│   ├── src/tests/              # Vitest component unit test suite (37 tests passing)
│   ├── e2e/                    # Playwright end-to-end browser specifications (9 tests passing)
│   ├── e2e-results/screenshots # 8 verified redacted screenshots across all route views
│   └── wrangler.toml           # Cloudflare Pages edge routing and security headers
├── scripts/ops/                # Sovereign Cloud Operations & Disaster Recovery CLI
│   ├── backup_snapshot.py      # AES-256-GCM encrypted sovereign backup snapshot creation
│   ├── restore_snapshot.py     # Bit-for-bit restore verification enforcing RTO/RPO SLAs
│   ├── rollback_drill.py       # End-to-end automated canary rollback drill CLI
│   └── run_migrations.py       # Alembic zero-downtime expand/contract migration runner
├── docs/                       # Complete Engineering, Clinical & Regulatory Dossier
│   ├── adr/                    # 33 Architectural Decision Records (ADR-001 to ADR-033)
│   ├── architecture/           # System specifications, C4 diagrams, and component contracts
│   ├── execution/              # Master tracking, decisions, work log, and release readiness
│   ├── ops/                    # Operations handbook, SLO/SLA specifications, and Prometheus alerts
│   ├── qa/                     # Playwright E2E reports, DevTools audits, and browser diagnostics
│   └── runbooks/               # Emergency DC failover, rollback, quarantine, and CERT-In runbooks
└── tests/                      # Full Backend Automated Test Suite (632 tests passing)
```

---

## 3. Quickstart Guide by Role

### For Clinicians (Registered Medical Practitioners):
1. Navigate to `https://app.minddm.in` (or local preview `http://localhost:4173`).
2. Log in with your clinical credentials. The **Outpatient Triage Review Queue** automatically organizes patients by clinical urgency (High-Priority, Routine, Data Deficit).
3. Click any patient row to open the **30-Second Pre-Consultation Summary Modal** showcasing HbA1c trajectory, eGFR slope, and PDC adherence.
4. Click any lab dot to inspect the **Certified Laboratory Source Provenance Modal** displaying raw lab values and SHA-256 PDF checksums.
5. Record your clinical review action in the **4-State Disposition Modal** (Acknowledge, Defer, Dismiss, Override). Prohibited causal terms (`caused by`, `due to`) are blocked in real time.

### For Care Coordinators:
1. Intake new patients in the **Patient Registry**. Phone numbers are automatically converted into HMAC-SHA256 hashes (`BR-REG-001`).
2. Import clinic CSV slips via the **Controlled Import Wizard**. Malformed rows are routed safely to the **Quarantine Review Queue** with zero silent drops.

### For Clinic Administrators:
1. Manage clinic staff RBAC accounts and MFA enforcement.
2. Review the tamper-evident **Chained Audit Ledger** with cryptographic SHA-256 digests.
3. Process patient DPDP erasure requests via **Two-Phase Cryptographic Dissociation**.

### For Systems & SRE Engineers:
```powershell
# 1. Execute backend test suite (632 tests)
$env:PYTHONPATH="src"
py -3.12 -m pytest tests/

# 2. Execute frontend Vitest component tests (37 tests)
npm --prefix frontend test -- --run

# 3. Execute Playwright browser E2E suite (9 tests)
npm --prefix frontend run test:e2e

# 4. Execute automated canary rollback drill
py -3.12 scripts/ops/rollback_drill.py

# 5. Inspect Prometheus metrics
curl http://localhost:8000/api/v1/system/metrics
```

---

## 4. Architectural Invariants Summary

| Invariant | Implementation Mechanism | Enforcement Guarantee |
| :--- | :--- | :--- |
| **Statutory Non-Device CDS** | `HeaderShell.tsx`, `SystemInfo` model, PDF exports | Permanent disclaimer; `is_diagnostic: false` |
| **5-Tier Medication Semantics** | `MedicationEvent` Pydantic models & PostgreSQL schema | Prescription $\ne$ ingestion; `is_inferred_ingestion = False` |
| **4-Tier Decoupled Timestamps** | `Observation` schema (`effective`, `recorded`, `received`, `available`) | Prevents temporal data leakage across time-series models |
| **Two-Phase Dissociation** | `retention.py` & `security_ops` API | Reconciles DPDP erasure with NMC 3-year record retention |
| **Zero-AWS Sovereign Cloud** | Cloudflare Pages + Zoho Catalyst AppSail (Chennai & Mumbai) | 100% Indian data residency; sub-20ms edge caching; sub-₹0.20/consultation cost |
| **Automated Canary Rollback** | `rollback_drill.py` & Alembic bidirectional migrations | Intercepts canary health failures and restores state in 0.3159s with zero data loss |
