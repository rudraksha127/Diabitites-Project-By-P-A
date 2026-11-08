# MIND-DM Service Level Objectives (SLO) & Service Level Agreement (SLA) Specification

**Document Identifier:** `OPS-SLO-01`  
**Version:** 1.0  
**Effective Date:** 2026-11-08  
**Scope:** Outpatient Clinic Follow-Up Operations (India-First B2B)  
**Infrastructure:** Cloudflare Pages/Edge + Zoho Sovereign Cloud (Chennai & Mumbai)

---

## 1. High-Availability & Operational Uptime SLAs

| Metric | Target SLA | Clinic Operating Window (07:00–22:00 IST) | Non-Clinic Hours (22:00–07:00 IST) | Measurement Interval |
| :--- | :---: | :---: | :---: | :---: |
| **System Availability** | **99.90%** | Max 45 mins downtime / month | Max 4 hours scheduled maintenance | Monthly Rolling |
| **API Endpoint Success Rate** | **$\ge 99.95\%$** | $< 0.05\%$ HTTP 5xx errors | $< 0.10\%$ HTTP 5xx errors | 5-Minute Sliding Window |
| **Edge Network Uptime** | **99.99%** | Cloudflare Enterprise CDN | Cloudflare Enterprise CDN | Continuous |

---

## 2. Recovery Objectives (RPO & RTO)

| Disaster Scenario | Recovery Point Objective (RPO) | Recovery Time Objective (RTO) | Automated Drill Frequency | SLA Verification Mechanism |
| :--- | :---: | :---: | :---: | :--- |
| **Primary DC Interruption (Chennai)** | **$< 5\text{ minutes}$** | **$< 15\text{ minutes}$** | Weekly automated failover drill | Automatic failover to Mumbai Hot-Standby |
| **Corrupted Database Release** | **$0\text{ seconds}$ (Rollback)** | **$< 3\text{ minutes}$** | Per-deployment canary drill | Alembic bidirectional migration downgrade + AES-256 snapshot restore |
| **Ransomware / Storage Loss** | **$< 5\text{ minutes}$** | **$< 30\text{ minutes}$** | Monthly bare-metal restoration | Immutable Zoho Sovereign Vault restore with SHA-256 validation |

---

## 3. Performance & Latency Budgets

| Endpoint / Operation Category | $p_{50}$ Target | $p_{95}$ Target | $p_{99}$ Target | SLA Breach Threshold |
| :--- | :---: | :---: | :---: | :---: |
| **Static Assets (Cloudflare Pages)** | $< 15\text{ ms}$ | $< 30\text{ ms}$ | $< 60\text{ ms}$ | $> 100\text{ ms}$ |
| **Clinical Review Queue (`GET /queue`)** | $< 20\text{ ms}$ | $< 45\text{ ms}$ | $< 80\text{ ms}$ | $> 150\text{ ms}$ |
| **Patient Profile & Timeline (`GET /timeline`)** | $< 25\text{ ms}$ | $< 50\text{ ms}$ | $< 90\text{ ms}$ | $> 200\text{ ms}$ |
| **In-Process CDS Inference (`POST /predict`)** | $< 8\text{ ms}$ | $< 25\text{ ms}$ | $< 45\text{ ms}$ | $> 50\text{ ms}$ |
| **Medication Batch CSV Import (`POST /batches`)** | $< 150\text{ ms}$ | $< 400\text{ ms}$ | $< 800\text{ ms}$ | $> 1,500\text{ ms}$ |

---

## 4. Clinical & Machine Learning Quality SLOs

| Clinical Quality Indicator | Target Objective | Enforcement Mechanism | Consequence of Breach |
| :--- | :---: | :--- | :--- |
| **Conformal Prediction Coverage** | **$\ge 90.0\%$** | Split conformal prediction calibration ($\alpha=0.10$) | Automated warning suppression & fallback to deterministic clinical heuristics |
| **Zero-Silent-Drop Guarantee** | **$100.0\%$** | Malformed rows routed to quarantine queue | Batch transaction aborted if quarantine write fails |
| **Non-Causal Language Compliance** | **$100.0\%$** | Deterministic regex audit engine (`assert_non_causal_contract`) | HTTP 422 Unprocessable Entity error returned |
| **Non-Device CDS Watermark Permanence** | **$100.0\%$** | Permanent disclaimer banner in DOM & PDF exports | Automated Playwright browser test fails build |
| **Zero PHI Leakage Invariant** | **$100.0\%$** | Recursive redaction engine (`assert_zero_phi_leak`) | Immediate fatal error; log entry suppressed |

---

## 5. Incident Severity & Escalation Matrix

| Severity | Definition | Response Time SLA | Resolution SLA | Executive Notification |
| :---: | :--- | :---: | :---: | :--- |
| **P0 — Critical** | Clinic unable to view review queues or consult patients; data corruption; security breach. | $< 15\text{ minutes}$ | $< 2\text{ hours}$ | Immediate call to CMO, CISO, and SRE Lead. CERT-In notification within 6h if cyber incident. |
| **P1 — High** | Core feature impaired (e.g., medication import blocked, high latency $> 200\text{ ms}$), fallback active. | $< 30\text{ minutes}$ | $< 4\text{ hours}$ | SRE Lead and Clinical Informatics Lead notified. |
| **P2 — Medium** | Non-critical component degraded (e.g. FHIR export sandbox error, slow background sync). | $< 2\text{ hours}$ | $< 24\text{ hours}$ | Addressed in daily operational standup. |
| **P3 — Low** | Cosmetic bug, minor telemetry warning, documentation clarification. | $< 24\text{ hours}$ | Next scheduled sprint | Logged in backlog. |
