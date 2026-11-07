# MIND-DM — Quality Attribute Scenarios (SEI Architecture Framework)

**Document Identifier:** `V2-P09-QAS-01`  
**Version:** 1.0 (Authoritative Non-Functional Requirements Specification)  
**Standard Compliance:** SEI Quality Attribute Workshop (QAW), ISO/IEC 25010  
**Status:** Approved for Implementation  

---

## 1. Scenario Formulation Structure

In accordance with the Software Engineering Institute (SEI) architecture framework, each quality attribute is expressed as a formal 6-part scenario:
- **Source of Stimulus:** The entity generating the request or trigger.
- **Stimulus:** The event arriving at the system.
- **Environment:** The operational conditions under which the stimulus occurs.
- **Artifact:** The system component or subsystem stimulated.
- **Response:** The system activity resulting from the stimulus.
- **Response Measure:** The measurable, testable metric demonstrating success.

---

## 2. Quality Attribute Scenarios

### 2.1 Scenario QA-01: Timeline Query Latency (Performance)
- **Source of Stimulus:** Clinician RMP opening an outpatient chart.
- **Stimulus:** HTTP request: `GET /api/v1/patients/{id}/timeline?window=24m`.
- **Environment:** Normal clinic operating hours; 50 concurrent active clinic consultations; 4G broadband connection.
- **Artifact:** API Gateway, FastAPI Timeline Engine, Redis Cache, PostgreSQL Database.
- **Response:** System verifies tenant authorization, checks Redis cache (or executes Polars temporal assembly), computes 24m eGFR slope and 180d PDC, packages dual-unit JSON response, and streams to client.
- **Response Measure:**
  - $p95$ API response latency is **$< 250\text{ ms}$**.
  - Client Initial Meaningful Paint occurs in **$< 1.5\text{ seconds}$**.
  - Client Full Interactive Canvas render occurs in **$< 2.5\text{ seconds}$**.

---

### 2.2 Scenario QA-02: Cross-Tenant Breach Prevention (Security / Confidentiality)
- **Source of Stimulus:** Authenticated user with valid JWT belonging to Clinic Tenant A.
- **Stimulus:** User attempts direct API request querying a `patient_id` belonging to Clinic Tenant B (IDOR attack).
- **Environment:** Production environment; standard HTTPS traffic.
- **Artifact:** FastAPI Tenant Middleware, PostgreSQL Row-Level Security (RLS) Engine.
- **Response:** Middleware extracts `tenant_id = 'Tenant A'`. PostgreSQL executes query with RLS filter `WHERE tenant_id = 'Tenant A'`. Database returns 0 rows. Application layer logs a critical security alert and returns HTTP 403 Forbidden.
- **Response Measure:**
  - Zero rows from Tenant B are returned ($100\%$ isolation guarantee).
  - Security event `SECURITY_CROSS_TENANT_VIOLATION` is logged in immutable audit sink in **$< 50\text{ ms}$**.

---

### 2.3 Scenario QA-03: Batch Ingestion Failure & Atomic Rollback (Fault Tolerance / Reliability)
- **Source of Stimulus:** Care Coordinator uploading a 500-row laboratory CSV.
- **Stimulus:** Row 412 contains a fatal database constraint violation (unmapped foreign key) during transaction processing.
- **Environment:** Production asynchronous ingestion worker.
- **Artifact:** Celery / ARQ Ingestion Worker, PostgreSQL Ingestion Batch Transaction.
- **Response:** Database transaction detects error and executes automatic `ROLLBACK`. Zero clean rows from the failed transaction are permanently orphaned in `observations`. The entire batch status transitions to `FAILED` with descriptive error logs.
- **Response Measure:**
  - Zero orphaned records left in database ($100\%$ transactional atomicity).
  - Rollback executes within **$< 500\text{ ms}$**.
  - User receives structured RFC 7807 error payload within **$< 2.0\text{ seconds}$**.

---

### 2.4 Scenario QA-04: High-Availability Failover & Disaster Recovery (Availability)
- **Source of Stimulus:** Physical hardware failure in Primary AWS Availability Zone (AZ-1).
- **Stimulus:** Primary PostgreSQL database instance experiences unrecoverable hypervisor crash.
- **Environment:** Production peak hours; live outpatient consultations in progress.
- **Artifact:** Amazon Aurora Multi-AZ PostgreSQL Cluster.
- **Response:** Aurora storage layer automatically detects failure; promotes standby replica in AZ-2 to Primary Writer role; updates DNS endpoint. Application connection pool reconnects with exponential backoff.
- **Response Measure:**
  - Recovery Point Objective (RPO): **$< 1\text{ minute}$** (zero committed data loss).
  - Recovery Time Objective (RTO): Failover completes and service resumes within **$< 60\text{ seconds}$** (well within statutory 2-hour SLA).

---

### 2.5 Scenario QA-05: Non-Device CDS Fail-Closed Safety (Clinical Safety)
- **Source of Stimulus:** Longitudinal timeline query for a patient with only 1 historical HbA1c observation in 24 months.
- **Stimulus:** Trajectory risk engine evaluates patient data for potential 90-day deterioration alert.
- **Environment:** Assistive CDS (Tier 2) operational mode.
- **Artifact:** Conformal CDS Prediction Engine (`src/mind_dm/risk_engine/`).
- **Response:** Engine checks conformal data sufficiency criteria ($\ge 2$ HbA1c observations required). Engine determines data is sparse and **explicitly ABSTAINS** from predicting. Card renders neutral status: *"Prediction Abstained: Longitudinal data sparse."*
- **Response Measure:**
  - Zero point predictions or hallucinations generated ($100\%$ compliance with abstention bound).
  - Statutory non-device watermark remains permanently displayed.

---

### 2.6 Scenario QA-06: DPDP Data Subject Right Erasure (Maintainability & Compliance)
- **Source of Stimulus:** Data Principal (Patient) exercising statutory Right to Erasure under DPDP Act 2023.
- **Stimulus:** Clinic Admin authorizes erasure request via Privacy Console.
- **Environment:** Production environment; patient has active clinical records from 8 months ago.
- **Artifact:** DPDP Privacy Engine, PostgreSQL Patient & Identifier Tables.
- **Response:** System checks National Medical Commission (NMC) 3-year record retention rule. Identifies clinical records must be legally retained. Permanently salts, hashes, and purges all PII (Name, Phone, Email, Address), replacing identity with an anonymous pseudonym while preserving unlinked clinical labs and medications.
- **Response Measure:**
  - Personal identifiable information completely irrecoverable ($100\%$ anonymization).
  - Statutory clinical record retention preserved.
  - End-to-end execution completes within statutory **$72\text{-hour}$** window.
