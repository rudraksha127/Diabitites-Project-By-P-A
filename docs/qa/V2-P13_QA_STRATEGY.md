# MIND-DM — Master Quality Assurance & Clinical Validation Strategy

**Document Identifier:** `V2-P13-STR-01`  
**Classification:** Quality Management System (QMS) Technical Standard  
**Standards Alignment:** ISO/IEC/IEEE 29110, FDA 21 CFR Part 820 / GMLP (Good Machine Learning Practice), CDSCO Medical Device Rules 2017  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Executive Summary & Dual-Track Philosophy

MIND-DM operates under a **Dual-Track Quality Strategy** that strictly decouples **Deterministic Software Quality Assurance** from **Probabilistic Clinical Model Validation**. Conflating these two domains represents a major risk in clinical AI systems.

```
+----------------------------------------------------------------------------------------------------+
|                                    MIND-DM DUAL-TRACK QA SYSTEM                                    |
+--------------------------------------------------+-------------------------------------------------+
|   TRACK 1: DETERMINISTIC SOFTWARE QA             |   TRACK 2: PROBABILISTIC MODEL VALIDATION       |
|   (Automated, CI-Gated, Repeatable)              |   (Prospective, Calibrated, Clinical-Gated)     |
+--------------------------------------------------+-------------------------------------------------+
| • Unit & Integration Testing (Pytest, Vitest)    | • Conformal Prediction Coverage (90% / 95%)     |
| • API Schema & Contract Testing (Schemathesis)   | • Alert Burden & Fatigue Rate (< 3 alerts/pt)   |
| • E2E Browser Journey Testing (Playwright)       | • Subgroup Fair Calibration (Age, Gender)       |
| • WCAG 2.2 AA Automated Accessibility (axe)      | • Temporal Dataset Drift & Sensor Degradation   |
| • Security Controls & Boundary Fuzzing (Bandit)  | • Shadow-Mode Comparison vs RMP Practice        |
| • Multi-Tenant Row-Level Security Verification   | • Multi-Center Prospective Clinical Trial (IRB) |
+--------------------------------------------------+-------------------------------------------------+
|   GATE: 100% Deterministic Pass in CI/CD         |   GATE: Human RMP & IRB Protocol Approval (D-016)|
+--------------------------------------------------+-------------------------------------------------+
```

### Inviolable Invariant
> **Software test completion does NOT constitute clinical efficacy or regulatory approval.** Synthetic tests prove that code executes according to software specifications; only prospective, IRB-approved clinical partner studies can validate diagnostic or predictive clinical utility (Decisions D-003, D-004, D-016).

---

## 2. Test Pyramid & Coverage Thresholds

| Test Level | Scope | Primary Framework | Minimum Coverage Target | CI Execution Frequency |
|:---|:---|:---|:---:|:---:|
| **Level 1: Unit Tests** | Domain models, biological validation, unit conversion, 4-tier timestamps, metrics | Pytest (Python), Vitest (TS) | $\ge 85\%$ line coverage | Every commit & PR |
| **Level 2: Contract & Schema** | OpenAPI 3.1.0 schema compliance, RFC 7807 problem details, parameter bounds | Schemathesis, openapi-spec-validator | 100% of documented routes | Every PR & nightly |
| **Level 3: Component & Visual** | React UI widgets, SVG timeline canvas, muted alert tokens | Playwright Component Testing, Storybook | 100% of design tokens | Every PR |
| **Level 4: End-to-End (E2E)** | Full clinical journeys (WF-01 to WF-11): login, batch import, timeline, CDS review | Playwright (Chromium/Firefox/WebKit) | 100% of P0 workflows | Every PR merge & deployment |
| **Level 5: Accessibility** | WCAG 2.2 Level AA compliance, contrast ratios, keyboard navigation | `@axe-core/playwright`, Chrome DevTools | Zero violations | Every PR |
| **Level 6: Security & Isolation**| Multi-tenant RLS boundaries, IDOR, JWT tampering, rate limits | Bandit, pytest-security, OWASP ZAP | Zero High/Critical findings | Every PR & nightly build |
| **Level 7: Performance & Load** | Timeline rendering $<250$ms, API latency p95 $<120$ms, 100 concurrent consults | Locust, Chrome DevTools Tracing | All SLAs satisfied | Weekly & release gates |

---

## 3. Synthetic Fixtures vs. Clinical Data Boundaries

To prevent accidental data leakage and ensure reproducible automated tests:
1. **Zero Real PHI in Automated Tests:** 100% of test fixtures use synthetic patient cohorts generated via Faker and clinical distributions matching published Indian epidemiological ranges (ICMR-INDIAB).
2. **Deterministic Pseudorandom Seeds:** All synthetic data generators run with fixed random seeds (`SEED=42`) to guarantee identical assertions across CI environments.
3. **Quarantine Staging Verification:** Test suites explicitly inject corrupt laboratory records (e.g., negative glucose, inverted dates, invalid units) to verify that the quarantine queue and alerting system trap anomalies without crashing.

---

## 4. Defect Severity & Escalation SLAs

| Defect Severity | Definition | Target Resolution SLA | Release Blocking? |
|:---|:---|:---:|:---:|
| **Blocker (S1)** | Clinical data corruption, cross-tenant RLS leak, failure to render statutory disclaimer, or application crash preventing outpatient consults. | **Immediate (< 4 hours)** | **YES — Halts all releases** |
| **Critical (S2)** | Core workflow disruption without workaround (e.g., CSV upload failure), incorrect biological unit conversion, or session management flaw. | **< 24 hours** | **YES — Halts release candidate** |
| **Major (S3)** | Non-critical UI glitch, performance degradation under heavy load, or minor accessibility contrast issue on secondary elements. | **< 3 business days** | No (can ship with waiver) |
| **Minor (S4)** | Cosmetic spacing anomaly, minor documentation typo, or non-blocking console telemetry warning. | **Next release cycle** | No |
