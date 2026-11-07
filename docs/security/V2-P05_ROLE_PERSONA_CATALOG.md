# MIND-DM — Role & Persona Security Catalog

**Document Identifier:** `V2-P05-ROLE-01`  
**Standard Compliance:** ISO/IEC 27001 (Access Control A.9), DPDP Act 2023, HIPAA Security Rule 45 CFR § 164.312(a)  
**Security Principle:** Principle of Least Privilege (PoLP) and Separation of Duties (SoD)  

---

## 1. Role Taxonomy Overview

To prevent privilege creep and ensure strict compliance with medical confidentiality standards, MIND-DM enforces **six mutually exclusive operational roles**. Every system user is bound to an authenticated identity and an explicit organization membership resolved exclusively by the server.

```mermaid
classDiagram
    class UserIdentity {
        +UUID user_id
        +String email
        +String full_name
        +Boolean is_active
        +MFAStatus mfa_verified
    }

    class OrgMembership {
        +UUID membership_id
        +UUID tenant_id
        +RoleName role
        +MembershipStatus status
        +Timestamp granted_at
    }

    class TenantOrg {
        +UUID tenant_id
        +String org_name
        +OrgType org_type
        +Boolean is_suspended
    }

    UserIdentity "1" -- "0..*" OrgMembership
    TenantOrg "1" -- "0..*" OrgMembership
```

---

## 2. Detailed Role Specifications

### 2.1 Role 1: Clinic Administrator (`ROLE_CLINIC_ADMIN`)
- **Real-World Persona:** Clinic Managing Director, Practice Manager, Hospital Department Administrator.
- **Scope & Purpose:** Manages clinic operations, user onboarding, role provisioning, billing, and organizational compliance.
- **Allowed Capabilities:**
  - Invite, modify, and revoke staff memberships within their `tenant_id`.
  - Configure clinic metadata, operating hours, and EHR integration credentials.
  - View clinic-wide operational telemetry (total patient count, active doctor count, import success rates).
  - Export organizational audit logs.
- **Explicit Restrictions:**
  - **CANNOT view patient medical records, lab values, or consultation notes** without an active clinical practitioner license or explicit physician authorization.
  - Cannot alter clinical decision algorithms or access other clinic tenants.

### 2.2 Role 2: Clinician / Registered Medical Practitioner (`ROLE_CLINICIAN_RMP`)
- **Real-World Persona:** Consultant Endocrinologist, Diabetologist, Consulting Physician (MBBS/MD/DM/DNB).
- **Scope & Purpose:** Primary clinical user responsible for outpatient diagnostic review, longitudinal trajectory evaluation, and treatment decisions.
- **Allowed Capabilities:**
  - Full read access to patient clinical timelines, laboratory histories, and medication ledgers within their tenant.
  - Create and sign consultation review notes, clinical encounter assessments, and follow-up orders.
  - View calibrated non-device CDS deterioration risk cards (once promoted) and one-click provenance modals.
  - Manually reconcile imported external lab data for their assigned patients.
- **Explicit Restrictions:**
  - Cannot modify organizational tenant configurations, invite administrative users, or bypass audit logging.
  - Cannot access patient records belonging to other clinic tenants.

### 2.3 Role 3: Care Coordinator / Clinic Nurse (`ROLE_CARE_COORDINATOR`)
- **Real-World Persona:** Staff Nurse, Certified Diabetes Educator, Front-Desk Clinical Assistant.
- **Scope & Purpose:** Pre-consultation patient intake, transcription of external lab reports, vitals recording, and appointment coordination.
- **Allowed Capabilities:**
  - Register new patients and update non-clinical master demographics.
  - Record pre-consultation vitals (BP, Weight, Random Glucose) and upload lab report files (PDF/CSV).
  - Initiate batch lab ingestion and view the quarantine review queue.
  - View patient appointment schedules and follow-up reminders.
- **Explicit Restrictions (Strictly Enforced Non-Clinical Boundary):**
  - **CANNOT sign or finalize clinical encounter notes.**
  - **CANNOT dismiss clinical safety warnings or modify active medication regimens.**
  - **CANNOT access raw model weights, research configurations, or tenant security settings.**

### 2.4 Role 4: Patient Contributor / Viewer (`ROLE_PATIENT_VIEWER`) — *Phase 2 Extension*
- **Real-World Persona:** Adult Patient (Age $\ge 18$) diagnosed with Type 2 Diabetes.
- **Scope & Purpose:** Access to personal longitudinal health records and optional self-monitoring submission (SMBG / vitals).
- **Allowed Capabilities:**
  - View own historical lab trajectory and current active medication list (read-only).
  - Submit self-monitored blood glucose (SMBG) readings and symptom logs.
  - Manage personal data privacy consent notices under DPDP Act 2023.
- **Explicit Restrictions:**
  - **Strictly isolated to own `patient_id`. Zero visibility into other patients.**
  - Cannot view internal clinical decision-support risk calculations or clinician private review notes.

### 2.5 Role 5: Research & Data Steward (`ROLE_RESEARCH_STEWARD`)
- **Real-World Persona:** Biostatistician, ML Research Scientist, Academic Clinical Fellow.
- **Scope & Purpose:** Offline statistical analysis, baseline benchmarking, and algorithm validation in segregated research environments.
- **Allowed Capabilities:**
  - Access approved, de-identified retrospective research datasets and synthetic cohort fixtures.
  - Execute offline benchmark scripts (`scripts/run_benchmarks.py`) and Optuna hyperparameter optimization.
  - View model performance metrics, calibration curves, and drift reports.
- **Explicit Restrictions:**
  - **ABSOLUTE BAN ON LIVE CLINICAL PHI ACCESS:** Research stewards have zero access to production clinic databases, cleartext patient names, or active clinic tenants. All data accessed is permanently de-identified and time-jittered.

### 2.6 Role 6: Platform Operator / SRE (`ROLE_PLATFORM_OPERATOR`)
- **Real-World Persona:** Antigravity / MIND-DM Cloud Infrastructure Engineer, Site Reliability Engineer.
- **Scope & Purpose:** Infrastructure health, deployment pipelines, database backup verification, and incident mitigation.
- **Allowed Capabilities:**
  - Manage cloud infrastructure, Kubernetes clusters, CI/CD pipelines, and synthetic staging environments.
  - View anonymized system metrics, latency percentiles, error rates, and infrastructure telemetry.
- **Explicit Restrictions:**
  - **ZERO DEFAULT ACCESS TO CLINICAL DATA:** Platform operators cannot query production database tables containing patient data.
  - Any emergency production access requires formal invocation of the audited **Break-Glass Policy** (`V2-P05_BREAK_GLASS_SUPPORT_POLICY.md`).

---

## 3. Organization Boundaries & Multi-Tenant Model

```
+-----------------------------------------------------------------------------------+
| PLATFORM ROOT TENANT (MIND-DM Global Infrastructure)                             |
|                                                                                   |
|  +------------------------------------+   +------------------------------------+  |
|  | TENANT A: Apollo Sugar Clinic      |   | TENANT B: Dr. Ramanathan Diabetes  |  |
|  | - Clinic Admin: Dr. A. Sharma      |   | - Clinic Admin: Dr. A. Ramanathan  |  |
|  | - Clinician: Dr. K. Iyer           |   | - Coordinator: Nurse Lakshmi       |  |
|  | - Coordinator: Nurse Priya         |   | - Patients: {P-B001 ... P-B850}    |  |
|  | - Patients: {P-A001 ... P-A1200}   |   +------------------------------------+  |
|  +------------------------------------+                     ▲                     |
|                   │                                         │                     |
|                   +──────── HARD ISOLATION WALL ────────────+                     |
|                     (PostgreSQL Row-Level Security: tenant_id)                    |
+-----------------------------------------------------------------------------------+
```

1. **Logical Isolation:** Every row in every multi-tenant table (`patients`, `observations`, `medication_events`, `encounters`, `imports`) contains an indexed, immutable `tenant_id` foreign key.
2. **Physical Enforcement:** PostgreSQL connection sessions execute `SET LOCAL app.current_tenant_id = '...'` upon request entry. Postgres Row-Level Security policies reject any query accessing rows where `tenant_id != current_setting('app.current_tenant_id')`.
3. **Cross-Tenant Prevention:** Attempting to query across tenant boundaries results in an immediate SQL exception, an HTTP 403 Forbidden response, and an urgent security alert logged to the SIEM.
