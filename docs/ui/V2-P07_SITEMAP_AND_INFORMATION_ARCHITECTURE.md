# MIND-DM — Sitemap & Information Architecture

**Document Identifier:** `V2-P07-IA-01`  
**Version:** 1.0 (Authoritative Information Architecture)  
**Standard Compliance:** ISO/IEC 12207, WCAG 2.2 Level AA  
**Status:** Approved for Frontend Implementation  

---

## 1. Information Architecture Overview

MIND-DM is organized around a clinician-first, high-density mental model. The user interface minimizes visual clutter while guaranteeing that critical clinical context (HbA1c trajectory, eGFR slope, and active medication regimen) is accessible within **one screen view** without tab switching during active patient consultations.

### Core Architectural Pillars
1. **Tenant-Scoped Routing:** Every authenticated route is bounded within an explicit organization tenant (`/:tenantSlug/...`).
2. **Role-Tailored Portals:** Navigation bars dynamically render only routes permitted for the authenticated user's role (`ROLE_CLINIC_ADMIN`, `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR`, `ROLE_RESEARCH_STEWARD`, `ROLE_PLATFORM_OPERATOR`).
3. **Deep Linking & Clinical State Preservation:** Every patient view, timeline zoom window, and filtered view maintains state in URL query parameters (e.g., `?window=24m&metric=hba1c&tab=medications`) to support frictionless browser refresh and bookmarking.
4. **Permanent Regulatory Watermark:** Every clinical view and trajectory canvas includes a persistent, non-dismissible non-device decision support footer.

---

## 2. Complete Application Sitemap

```
MIND-DM Application Root (https://app.mind-dm.in)
│
├── Public & Authentication Routes (Unauthenticated / Public Boundary)
│   ├── /login                                    [PG-AUTH-01] Identity Login (Email/Password + TOTP)
│   ├── /mfa-enroll                               [PG-AUTH-02] TOTP Authenticator Pairing
│   ├── /invite/accept?token=:invitationToken     [PG-AUTH-03] Staff Onboarding Password & Policy Acceptance
│   ├── /forgot-password                          [PG-AUTH-04] Self-Service Password Recovery
│   └── /terms-and-privacy                        [PG-PUB-01]  DPDP Act 2023 Statutory Privacy Notice
│
├── Organization Tenant Root (/:tenantSlug/) [Authenticated & Tenant Isolated]
│   │
│   ├── Clinician & Care Coordinator Workspaces
│   │   ├── /dashboard                            [PG-CLN-01] Outpatient Queue & Consultation Roster
│   │   ├── /patients                             [PG-PAT-01] Patient Master Directory & Search
│   │   ├── /patients/new                         [PG-PAT-02] Patient Intake & ABHA Linking Modal/Page
│   │   ├── /patients/:patientId                  [PG-PAT-03] Longitudinal Patient Workspace (Timeline & Summary)
│   │   │   ├── /timeline                         (Active Longitudinal Canvas: HbA1c, eGFR, BP, Meds)
│   │   │   ├── /medications                      (5-Tier Medication Ledger & PDC Refill Gaps)
│   │   │   ├── /observations                     (Tabular Lab History & Dual SI Units)
│   │   │   ├── /encounters                       (Historical Visit Notes & Addendums)
│   │   │   └── /documents                        (Uploaded Diagnostic PDFs & Scans)
│   │   ├── /patients/:patientId/vitals/new       [PG-OBS-01] Point-of-Care Vitals Intake
│   │   ├── /patients/:patientId/encounter/active [PG-CLN-02] Active Consultation Documentation Pane
│   │   └── /duplicates                           [PG-MRG-01] Duplicate Candidate Resolution Queue
│   │
│   ├── Data Ingestion & Reconciliation
│   │   ├── /ingestion                            [PG-ING-01] Batch Ingestion Hub (CSV/JSON/PDF Drag-and-Drop)
│   │   ├── /ingestion/batches/:batchId           [PG-ING-02] Batch Detail, Quarantine Queue & Rollback View
│   │   └── /ingestion/quarantine                 [PG-ING-03] Global Organization Quarantine Manager
│   │
│   ├── Clinic Administration & Compliance (Clinic Admin Only)
│   │   ├── /admin/clinic                         [PG-ADM-01] Clinic Profile, Working Hours & Ranges
│   │   ├── /admin/staff                          [PG-ADM-02] Staff Management & Role Provisioning
│   │   ├── /admin/audit-log                      [PG-AUD-01] Immutable Audit Ledger Explorer & Chaining Check
│   │   └── /admin/privacy-requests               [PG-DPDP-01] DPDP Data Subject Rights Manager (72h SLA Tracker)
│   │
│   └── Patient Self-Service Portal (ROLE_PATIENT_VIEWER) — [Phase 2 Optional Module]
│       ├── /portal/overview                      [PG-PT-01] Patient Personal Health Record (Labs & Regimen)
│       ├── /portal/vitals/log                    [PG-PT-02] Patient Self-Reported SMBG & Symptom Log
│       └── /portal/privacy-consent               [PG-PT-03] DPDP Consent Management & Withdrawal Request
│
├── Segregated Research & Analytics Mart (/research/) [ROLE_RESEARCH_STEWARD Only]
│   ├── /research/benchmarks                      [PG-RES-01] Offline Baseline Model Performance & ROC-AUC
│   ├── /research/conformal-calibration           [PG-RES-02] Conformal Coverage Diagnostics (90% Guarantee)
│   └── /research/cohort-explorer                 [PG-RES-03] De-identified Synthetic Research Cohort Browser
│
└── Platform Operations (/ops/) [ROLE_PLATFORM_OPERATOR Only]
    ├── /ops/tenants                              [PG-OPS-01] Multi-Tenant Infrastructure Health & Telemetry
    ├── /ops/break-glass                          [PG-OPS-02] Dual-Custody Break-Glass Emergency Session Portal
    └── /ops/system-metrics                       [PG-OPS-03] Latency (p95), Database Pools & S3 Storage Health
```

---

## 3. Role-Based Navigation Trees

### 3.1 Clinician RMP Navigation Structure
- **Global Header:** Clinic Tenant Selector, Search Input (`Cmd+K` global patient search), User Avatar & Logout.
- **Primary Sidebar Navigation:**
  - 📋 **Outpatient Queue** (`/dashboard`): Today's checked-in patients, appointment status, quick vitals overview.
  - 👥 **Patients** (`/patients`): Searchable roster with last visit date, HbA1c badge, and renal alerts.
  - 🔄 **Duplicate Queue** (`/duplicates`): Badge showing pending potential duplicate records requiring doctor merge.
  - 📥 **Batch Ingestion** (`/ingestion`): Access to lab uploads and batch reviews.
- **Contextual Patient Sub-Navigation:**
  - 📈 **Longitudinal Timeline** (`/:patientId/timeline`)
  - 💊 **Medication Ledger** (`/:patientId/medications`)
  - 🧪 **Lab Observations** (`/:patientId/observations`)
  - 📝 **Consultation History** (`/:patientId/encounters`)

### 3.2 Care Coordinator Navigation Structure
- **Primary Sidebar Navigation:**
  - 📋 **Clinic Intake Roster** (`/dashboard`): Check-in patients, trigger vitals intake.
  - 👥 **Patient Registry** (`/patients`): Register new patient, capture DPDP consent.
  - 🩺 **Record Vitals** (`/patients/:id/vitals/new`): Quick point-of-care BP, capillary glucose, and BMI.
  - 📥 **Upload Lab Reports** (`/ingestion`): Batch upload CSV/PDF, resolve quarantined rows.
  - 🔄 **Duplicate Check** (`/duplicates`): Propose merge candidates for clinician sign-off.

### 3.3 Clinic Administrator Navigation Structure
- **Primary Sidebar Navigation:**
  - ⚙️ **Clinic Configuration** (`/admin/clinic`): Clinic licensing, operating hours, lab reference defaults.
  - 👨‍⚕️ **Staff Management** (`/admin/staff`): Invite doctors and nurses, manage MFA status, revoke access.
  - 🛡️ **Audit Ledger** (`/admin/audit-log`): View cryptographically chained access and export logs.
  - 📜 **DPDP Privacy Requests** (`/admin/privacy-requests`): Track 72-hour subject rights fulfillment.

---

## 4. Responsive Breakpoint & Viewport Rules

MIND-DM targets three standard device categories commonly deployed in Indian clinical environments:

| Viewport Category | Breakpoint Range | Target Device | Layout Strategy |
|:---|:---|:---|:---|
| **Desktop / Clinical Workstation** | $\ge 1280\text{ px}$ | Consultation Room PCs, Laptops, 24" Monitors | Dual-pane high-density layout: Left pane displays interactive timeline and CDS summary; Right pane displays active consultation note editor. |
| **Tablet / COW (Computer-on-Wheels)** | $768\text{ px} - 1279\text{ px}$ | iPad, Samsung Galaxy Tab, Clinical Nursing Tablets | Single column with collapsible drawer navigation. Timeline canvas auto-scales with pinch-to-zoom; note pane opens as sliding bottom sheet. |
| **Mobile / Handheld** | $< 768\text{ px}$ | Care Coordinator smartphone, emergency physician access | Stacked card view. Trajectory graphs switch to simplified sparklines; table rows collapse into expandable cards. Critical alerts pin to top banner. |

---

## 5. Breadcrumb & Deep Linking URL Conventions

All URLs follow strict RESTful resource hierarchies and preserve clinical context:
- `/apollo-sugar/patients/p-402/timeline?window=24m&focus=hba1c&prov=obs-892`
  - Deep-links directly to patient `p-402`, sets time horizon to 24 months, highlights HbA1c curve, and automatically opens the provenance popover for observation `obs-892`.
- `/apollo-sugar/ingestion/batches/b-101?view=quarantine&row=14`
  - Opens batch `b-101` directly focused on quarantined row 14 for rapid correction.
- **Breadcrumb trail example:**
  `Clinic Hub > Patients > Ananya Sen (P-402) > Longitudinal Timeline > Observation Obs-892 (Dr. Lal PathLabs)`
