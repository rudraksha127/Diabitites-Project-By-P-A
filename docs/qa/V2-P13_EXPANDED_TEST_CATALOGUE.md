# MIND-DM — Expanded Master Test Catalogue

**Document Identifier:** `V2-P13-CAT-01`  
**Classification:** Quality Assurance Operational Specification  
**Coverage:** 50+ Traceable Test Cases across 8 Test Disciplines  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Domain Unit Tests (UT)

| Test ID | Module | Target Function / Invariant | Test Input / Scenario | Expected Outcome |
|:---|:---|:---|:---|:---|
| **UT-BIO-01** | `domain.validation` | Biological HbA1c Plausibility | HbA1c = `2.5%` and `28.0%` | Raises `BiologicalOutOfBoundsException` |
| **UT-BIO-02** | `domain.validation` | Biological Fasting Glucose Bounds | FPG = `-10 mg/dL` and `1600 mg/dL` | Raises `BiologicalOutOfBoundsException` |
| **UT-BIO-03** | `domain.units` | Glucose Unit Conversion | Convert `180 mg/dL` to `mmol/L` | Returns `10.0 mmol/L` ($\pm 0.05$) |
| **UT-BIO-04** | `domain.units` | Inverted Fasting/Postprandial Check| Fasting = `220 mg/dL`, Postprandial = `110 mg/dL` | Returns warning flag `INVERTED_MEAL_GLUCOSE` |
| **UT-TIM-01** | `domain.temporal` | 4-Tier Timestamp Separation | Ingest lab with distinct sample draw vs lab reporting time | Preserves `effective_time != recorded_time != received_time` |
| **UT-MED-01** | `domain.medication` | 5-Tier Semantic Hierarchy | Ingest prescription, refill, and patient diary | Enforces tiers `1_PRESCRIPTION`, `2_DISPENSING`, `4_SELF_REPORT` |
| **UT-MED-02** | `domain.adherence` | Proportion of Days Covered (PDC) | 3 dispensings of 30-day supply over 180-day window | Returns `PDC = 0.50` (50% adherence) |

---

## 2. API Contract & Security Tests (CT / SEC)

| Test ID | Endpoint | Test Scenario | Request Payload / Header | Expected Response |
|:---|:---|:---|:---|:---|
| **CT-AUT-01** | `GET /patients` | Unauthenticated Request | No `Authorization` header | `401 Unauthorized` with `AUTH_UNAUTHORIZED` |
| **CT-AUT-02** | `POST /cds/evaluate` | RBAC Negative Test | Care Coordinator Bearer JWT | `403 Forbidden` (`AUTH_FORBIDDEN`) |
| **CT-AUT-03** | `POST /encounters/{id}/sign` | Admin Clinical Sign Negative | Clinic Admin Bearer JWT | `403 Forbidden` (`AUTH_FORBIDDEN`) |
| **CT-RLS-01** | `GET /patients/{id}` | Multi-Tenant IDOR Attack | Clinician in Tenant A queries Patient in Tenant B | `404 Not Found` (Zero cross-tenant leakage) |
| **CT-IDM-01** | `POST /patients/{id}/vitals` | Mutational Idempotency | Send identical payload with same `Idempotency-Key` twice | Both return `201 Created` with identical record ID; 1 row in DB |
| **CT-SAF-01** | `POST /cds/evaluate` | Statutory Disclaimer Contract | Valid clinician request with patient history | Body contains `is_diagnostic: false` & non-device disclaimer |
| **CT-ERR-01** | All Endpoints | RFC 7807 Standard Error Body | Trigger validation error | `Content-Type: application/problem+json` with standard keys |

---

## 3. Ingestion & Data Integrity Tests (ING)

| Test ID | Module | Scenario | Ingestion Artifact | Expected Behavior |
|:---|:---|:---|:---|:---|
| **ING-CSV-01** | `ingestion.csv` | Well-Formed Batch Ingestion | 50-row valid clinical CSV | `201 Created`; 50 rows inserted; batch status `COMPLETED` |
| **ING-CSV-02** | `ingestion.csv` | Corrupted Field Types | CSV with text strings in numeric glucose column | Row routed to `quarantined_observations`; batch logs warning |
| **ING-ROL-01** | `ingestion.rollback`| Atomic Batch Rollback | Dispatch `POST /ingestion/batches/{id}/rollback` | All 50 rows deleted in atomic transaction; audit entry logged |
| **ING-DUP-01** | `ingestion.dedup` | Duplicate Observation Prevention | Re-upload identical CSV with matching timestamp & lab | Duplicate detection marks rows `DUPLICATE_IGNORED` |
| **ING-MAL-01** | `ingestion.security`| Zip Bomb / Oversized Upload | Multipart file $>25$MB | Gateway returns `413 Payload Too Large` |

---

## 4. End-to-End User Journey Tests (E2E - Playwright)

| Test ID | User Role | Workflow | Primary Action Steps | Verification Criteria |
|:---|:---|:---|:---|:---|
| **E2E-CLN-01** | Clinician (RMP) | Pre-Consultation Chart Review (WF-01) | Login -> Search Patient -> View Timeline -> Click HbA1c Dot | Provenance modal opens in $<250$ms showing raw certified lab value |
| **E2E-CLN-02** | Clinician (RMP) | Clinical Decision Support Review (WF-03) | Open patient with deteriorating trajectory -> Inspect CDS Card | Card displays non-diagnostic disclaimer, calibrated risk, and no prescription |
| **E2E-CLN-03** | Clinician (RMP) | Encounter Completion & Sign-Off (WF-04) | Enter clinical notes -> Click 'Sign & Complete Encounter' | Encounter locked; watermark displayed; status updated to `SIGNED` |
| **E2E-CRD-01** | Care Coordinator | Batch Lab Upload & Quarantine Review (WF-05)| Upload CSV with 1 outlier -> Open Quarantine Queue -> Correct value | Outlier reviewed, corrected, and transferred to active observations |
| **E2E-ADM-01** | Clinic Admin | DPDP Erasure Request Processing (WF-10) | Receive erasure ticket -> Execute Cryptographic Dissociation | Direct identifiers wiped; clinical history preserved in pseudonymized vault |

---

## 5. Accessibility Tests (A11Y)

| Test ID | Target View | Accessibility Rule | Tool / Standard | Acceptance Threshold |
|:---|:---|:---|:---|:---|
| **A11Y-CON-01** | Timeline Canvas & CDS Cards | Contrast Ratio | Axe-core / WCAG 2.2 AA | Normal text $\ge 4.5:1$, Large text $\ge 3:1$, UI borders $\ge 3:1$ |
| **A11Y-KBD-01** | Complete Navigation & Forms | Keyboard Navigation | Manual Tab/Shift-Tab & Playwright | 100% interactive controls focusable; visible focus ring; no trap |
| **A11Y-SCR-01** | Clinical Trajectory & Alert Cards | Screen Reader Compatibility | NVDA / ChromeVox ARIA audit | Multi-modal status (text + icon + color); ARIA live regions for updates |

---

## 6. Performance & Scalability Tests (PERF)

| Test ID | Target System | Scenario | Load Parameters | SLA Threshold |
|:---|:---|:---|:---|:---|
| **PERF-UI-01** | Web Client Timeline | Render 2-year longitudinal history (500 events) | Synthetic timeline fixture | Canvas paint $<250$ms; frame rate $\ge 60$ fps |
| **PERF-API-01** | REST API Gateway | Concurrent Patient Timeline Queries | 100 concurrent virtual users (Locust) | Latency p95 $<120$ms, p99 $<250$ms, error rate $0.0\%$ |
| **PERF-CDS-01** | In-Process CDS Engine | Model inference on 100 historical data points | 50 concurrent evaluation requests | Inference execution time $<45$ms per patient |

---

## 7. Disaster Recovery & Security Forensics Tests (DR / AUD)

| Test ID | Target Subsystem | Drill Scenario | Procedure | Acceptance Gate |
|:---|:---|:---|:---|:---|
| **DR-PITR-01** | PostgreSQL RDS | Point-In-Time Database Restoration | Simulate accidental table drop; trigger PITR | DB restored to within 5 minutes of target; zero data corruption |
| **AUD-IMM-01** | Clinical Event Tables | SQL Update/Delete Tampering Drill | Attempt `UPDATE observations SET canonical_value=5.0` | PostgreSQL trigger rejects mutation; raises database exception |
| **AUD-LOG-01** | Log Formatting Filter | Log Cleartext PHI Leakage Audit | Inject patient name into request header; inspect stdout | Name replaced with `[REDACTED_PII]` in application log |
