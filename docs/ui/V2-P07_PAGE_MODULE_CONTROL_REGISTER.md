# MIND-DM — Page, Module, Feature & Control Register

**Document Identifier:** `V2-P07-REG-01`  
**Version:** 1.0 (Authoritative Control Inventory)  
**Standard Compliance:** ISO/IEC 12207, WCAG 2.2 Level AA  
**Status:** Approved for Frontend Implementation  

---

## 1. Register Architecture & Acceptance Invariants

In accordance with the Acceptance Gate criteria for Prompt V2-P07:
1. **Zero Decorative Deception:** No UI element may appear interactive (via hover states, drop shadows, or button stylings) without an underlying executable action or defined disabled tooltip.
2. **Deterministic Control Mapping:** Every control maps to an explicit action, validation rule, RBAC policy, API endpoint, linked PRD requirement, and `data-testid`.
3. **Phased Module Gating:** Unconfirmed or post-MVP capabilities are explicitly designated as `OPTIONAL (Phase 2)` or `FUTURE RESEARCH (Phase 3+)`.

---

## 2. Global Shell & Layout Controls

### Page: Global Navigation Shell (All Authenticated Pages)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-SHL-001` | Link / Logo | "MIND-DM Logo" | Navigates to default role dashboard (`/dashboard`). | Non-null tenant session | Authenticated User | Client Router | `REQ-F-001` | `nav-logo-home` | MVP |
| `CTL-SHL-002` | Search Input | "Search patients (Cmd+K)" | Opens global command search modal with live debounced autocomplete. | Min 2 chars; Sanitized alphanumeric | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR` | `GET /api/v1/patients/search?q={query}` | `REQ-F-004` | `global-patient-search-input` | MVP |
| `CTL-SHL-003` | Dropdown | "Tenant Switcher" | Displays active clinic name; allows switching if user holds multiple memberships. | User must belong to target tenant | Authenticated User | `GET /api/v1/auth/tenants` | `REQ-F-001` | `tenant-switcher-dropdown` | MVP |
| `CTL-SHL-004` | Button | "User Profile / Avatar" | Opens user menu: shows email, role badge, MFA status, and Logout. | None | Authenticated User | Client State | `REQ-F-002` | `user-profile-menu-btn` | MVP |
| `CTL-SHL-005` | Button | "Log Out" | Terminates session, clears local storage tokens, calls logout endpoint. | None | Authenticated User | `POST /api/v1/auth/logout` | `REQ-F-003` | `logout-submit-btn` | MVP |
| `CTL-SHL-006` | Footer Text | "Statutory Watermark" | Persistent footer: "Informational Decision Support Only. Treat the Patient, Not the Prediction." | Non-editable; static text | Public / All | N/A | `REQ-F-022` | `statutory-disclaimer-watermark` | MVP |

---

## 3. Patient Roster & Intake Controls

### Page: Patient Master Directory (`/patients`)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-PAT-001` | Button | "+ Register Patient" | Opens Patient Registration Intake Modal. | Active tenant session | `ROLE_CARE_COORDINATOR`, `ROLE_CLINICIAN_RMP` | Client Router / Modal | `REQ-F-004` | `patient-register-open-btn` | MVP |
| `CTL-PAT-002` | Input | "Filter by Name / ID" | Real-time filter of patient roster table (debounced 250ms). | Regex: `^[a-zA-Z0-9\s\-]+$` | `ROLE_CARE_COORDINATOR`, `ROLE_CLINICIAN_RMP` | `GET /api/v1/patients` | `REQ-F-004` | `patient-roster-filter-input` | MVP |
| `CTL-PAT-003` | Select | "Sort By" | Sorts table by: Latest Visit, HbA1c (High-to-Low), Name, Alert Status. | Enum: `[latest_visit, hba1c_desc, name_asc, alert_priority]` | Authenticated Staff | Client State / Query Param | `REQ-F-013` | `patient-roster-sort-select` | MVP |
| `CTL-PAT-004` | Table Row | Patient Roster Item | Clicking row navigates to `/patients/:patientId/timeline`. | Valid UUID `patientId` | Authenticated Staff | `GET /api/v1/patients/:id` | `REQ-F-013` | `patient-row-{patientId}` | MVP |

### Modal: Patient Registration Intake (`/patients/new`)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-REG-001` | Text Input | "Full Name" | Captures patient legal name. | 2 to 100 characters; letters, spaces, hyphens | `ROLE_CARE_COORDINATOR`, `ROLE_CLINICIAN_RMP` | Form State | `REQ-F-004` | `intake-fullname-input` | MVP |
| `CTL-REG-002` | Number Input | "Year of Birth / Age" | Captures birth year or age in years. | Year: $1920 \le \text{YOB} \le 2010$ (Age $\ge 18$) | Staff | Form State | `REQ-F-004` | `intake-yob-input` | MVP |
| `CTL-REG-003` | Select | "Biological Sex" | Selects biological sex. | Enum: `[MALE, FEMALE, OTHER]` | Staff | Form State | `REQ-F-004` | `intake-sex-select` | MVP |
| `CTL-REG-004` | Tel Input | "Mobile Phone" | Captures 10-digit Indian phone number. | Regex: `^[6-9]\d{9}$` | Staff | Form State | `REQ-F-004` | `intake-phone-input` | MVP |
| `CTL-REG-005` | Text Input | "ABHA ID (Optional)" | Captures Ayushman Bharat Health Account ID. | Format: 14 digits or valid PHR handle | Staff | Form State | `REQ-NF-008` | `intake-abha-input` | MVP |
| `CTL-REG-006` | Checkbox | "Purpose A: Clinical Care" | Consent for clinical care record processing. | **Mandatory** for registration | Patient / Staff Proxy | Form State | `REQ-F-006` | `consent-purpose-a-checkbox` | MVP |
| `CTL-REG-007` | Checkbox | "Purpose B: Reminders" | Consent for quarterly testing reminders via SMS/WhatsApp. | Optional | Patient / Staff Proxy | Form State | `REQ-F-006` | `consent-purpose-b-checkbox` | MVP |
| `CTL-REG-008` | Checkbox | "Purpose C: Research" | Consent for de-identified trajectory inclusion in research. | Optional | Patient / Staff Proxy | Form State | `REQ-F-006` | `consent-purpose-c-checkbox` | MVP |
| `CTL-REG-009` | Button | "Submit Registration" | Dispatches intake payload; triggers duplicate check. | Disabled until Purpose A checked and fields valid | Staff | `POST /api/v1/patients` | `REQ-F-004` | `intake-submit-btn` | MVP |

---

## 4. Longitudinal Clinical Timeline Workspace (`/patients/:id/timeline`)

### Module: 30-Second Glanceable Summary Header

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-SUM-001` | Metric Card | "Latest HbA1c Card" | Displays latest HbA1c value, test date, and $\Delta$ from baseline. | Displays SI units (%) and IFCC (mmol/mol) | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR` | Timeline API | `REQ-F-014` | `glance-hba1c-card` | MVP |
| `CTL-SUM-002` | Metric Card | "Renal eGFR Card" | Displays current eGFR ($mL/min/1.73m^2$), CKD stage, and 24m slope. | Highlight in amber if eGFR $<60$; red if $<30$ | Clinical Staff | Timeline API | `REQ-F-014` | `glance-egfr-card` | MVP |
| `CTL-SUM-003` | Metric Card | "Blood Pressure Card" | Displays latest SBP/DBP and 90-day mean. | Highlight in amber if $\text{SBP} \ge 140$ or $\text{DBP} \ge 90$ | Clinical Staff | Timeline API | `REQ-F-014` | `glance-bp-card` | MVP |
| `CTL-SUM-004` | Metric Card | "Adherence Stability Badge" | Displays rolling 180-day PDC metric (e.g. "PDC: 68% — Gap Detected"). | Red if $<80\%$; Green if $\ge 80\%$; Grey if `UNAVAILABLE` | Clinical Staff | Timeline API | `REQ-F-012` | `glance-adherence-badge` | MVP |

### Module: Interactive Longitudinal Canvas

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-CAN-001` | Canvas / SVG | "Longitudinal Chart" | Interactive multi-track trajectory plotting HbA1c, eGFR, Glucose, BP. | Render latency $<1.5\text{s}$; Pan & Zoom support | Clinical Staff | `GET /api/v1/patients/:id/timeline` | `REQ-F-013` | `longitudinal-canvas-container` | MVP |
| `CTL-CAN-002` | Button Group | "Zoom: 6m / 1y / 2y / All" | Adjusts time scale of timeline canvas. | Enum: `[6m, 12m, 24m, all]` | Clinical Staff | Client State / Query Param | `REQ-F-013` | `timeline-zoom-btn-{range}` | MVP |
| `CTL-CAN-003` | Interactive Node | "Data Point Circle" | Clicking any plotted lab node opens Provenance Popover. | Valid `observation_id` | Clinical Staff | `GET /api/v1/observations/:id/provenance` | `REQ-F-015` | `obs-node-{obsId}` | MVP |
| `CTL-CAN-004` | Popover Modal | "Provenance Popover" | Displays: Raw Lab Value, Lab Center Name, Reporting Pathologist, Date. | Static read-only metadata | Clinical Staff | Provenance API | `REQ-F-015` | `provenance-popover-modal` | MVP |
| `CTL-CAN-005` | Track Lane | "Medication Timeline Bar" | Horizontal swimlane displaying duration of active prescribed drugs. | Preserves 5-tier classification | Clinical Staff | Timeline API | `REQ-F-010` | `medication-track-lane` | MVP |

### Module: Assistive CDS Warning Card (Tier 2 CDS)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-CDS-001` | Card Container | "CDS Trajectory Alert" | Amber warning card showing 90-day projected HbA1c range $[8.6\%, 9.3\%]$. | Must include conformal 90% coverage badge | `ROLE_CLINICIAN_RMP` Only | `GET /api/v1/cds/evaluate` | `REQ-F-021` | `cds-warning-card` | MVP |
| `CTL-CDS-002` | Button | "Acknowledge Alert" | Logs physician review of alert; dismisses visual card. | None | `ROLE_CLINICIAN_RMP` | `POST /api/v1/cds/warnings/:id/acknowledge` | `REQ-F-020` | `cds-acknowledge-btn` | MVP |
| `CTL-CDS-003` | Button | "Dismiss (Override)" | Prompts for clinical override rationale; dismisses card. | Mandatory text reason ($>5$ chars) | `ROLE_CLINICIAN_RMP` | `POST /api/v1/cds/warnings/:id/dismiss` | `REQ-F-020` | `cds-dismiss-btn` | MVP |
| `CTL-CDS-004` | Badge | "Statutory Watermark" | "Non-Device Assistive CDS. Clinician retains 100% authority." | Permanent element; no close button | All | Static | `REQ-F-022` | `cds-statutory-notice-badge` | MVP |

---

## 5. 5-Tier Medication Ledger Controls (`/patients/:id/medications`)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-MED-001` | Button | "+ Add Medication Event" | Opens 5-tier medication entry modal. | Active patient context | `ROLE_CARE_COORDINATOR`, `ROLE_CLINICIAN_RMP` | Modal State | `REQ-F-010` | `med-add-event-btn` | MVP |
| `CTL-MED-002` | Select | "Event Tier" | Selects tier: Prescription / Dispensing / Admin / Self-Report. | Enum: 1 to 5 | Staff | Form State | `REQ-F-010` | `med-tier-select` | MVP |
| `CTL-MED-003` | Autocomplete | "Brand / Molecule Search" | Autocomplete search of Indian commercial drugs and generic concepts. | Min 2 chars; resolves to RxNorm concept | Staff | `GET /api/v1/medications/search?q={query}` | `REQ-F-011` | `med-brand-search-input` | MVP |
| `CTL-MED-004` | Text Input | "Dosage & Frequency" | Specifies dose strength and administration frequency (e.g. 500mg BD). | Free text / Structured format | Staff | Form State | `REQ-F-010` | `med-dosage-input` | MVP |
| `CTL-MED-005` | Number Input | "Days of Supply" | Captures number of days covered by dispensing or prescription. | $1 \le \text{Days} \le 365$ | Staff | Form State | `REQ-F-012` | `med-days-supply-input` | MVP |
| `CTL-MED-006` | DatePicker | "Start Date" | Date when therapy began or was dispensed. | Date $\le \text{Today}$ | Staff | Form State | `REQ-F-010` | `med-start-date-picker` | MVP |
| `CTL-MED-007` | Button | "Save Medication Event" | Commits medication event to ledger; updates PDC cache. | Validates non-null drug, tier, and dates | Staff | `POST /api/v1/medications/events` | `REQ-F-010` | `med-save-event-btn` | MVP |
| `CTL-MED-008` | Table | "Medication Ledger Table" | Renders table of active and historical regimens with tier badges. | Sortable by Start Date, Drug Name, Tier | Clinical Staff | `GET /api/v1/patients/:id/medications` | `REQ-F-010` | `med-ledger-table` | MVP |

---

## 6. Point-of-Care Vitals Intake (`/patients/:id/vitals/new`)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-VIT-001` | Number Input | "Systolic BP (mmHg)" | Captures sitting systolic blood pressure. | $60 \le \text{SBP} \le 260\text{ mmHg}$ | `ROLE_CARE_COORDINATOR`, `ROLE_CLINICIAN_RMP` | Form State | `REQ-F-009` | `vitals-sbp-input` | MVP |
| `CTL-VIT-002` | Number Input | "Diastolic BP (mmHg)" | Captures sitting diastolic blood pressure. | $40 \le \text{DBP} \le 160\text{ mmHg}$; $\text{SBP} > \text{DBP} + 10$ | Staff | Form State | `REQ-F-009` | `vitals-dbp-input` | MVP |
| `CTL-VIT-003` | Number Input | "Body Weight (kg)" | Captures body weight. | $20.0 \le \text{Weight} \le 300.0\text{ kg}$ | Staff | Form State | `REQ-F-009` | `vitals-weight-input` | MVP |
| `CTL-VIT-004` | Number Input | "Height (cm)" | Captures body height. | $80.0 \le \text{Height} \le 240.0\text{ cm}$ | Staff | Form State | `REQ-F-009` | `vitals-height-input` | MVP |
| `CTL-VIT-005` | Text (Read-Only) | "Computed BMI" | Automatically displays computed BMI ($kg/m^2$) and category. | Auto-computed: $\text{Weight}/(\text{Height}/100)^2$ | Staff | Client Calc | `REQ-F-009` | `vitals-bmi-display` | MVP |
| `CTL-VIT-006` | Number Input | "Capillary Glucose (mg/dL)" | Captures point-of-care glucometer reading. | $20 \le \text{Glucose} \le 800\text{ mg/dL}$ | Staff | Form State | `REQ-F-009` | `vitals-glucose-input` | MVP |
| `CTL-VIT-007` | Select | "Glucose Timing" | Selects fasting, postprandial (2h), or random. | Enum: `[FASTING, POSTPRANDIAL, RANDOM]` | Staff | Form State | `REQ-F-008` | `vitals-glucose-timing-select` | MVP |
| `CTL-VIT-008` | Button | "Save Vitals" | Commits vitals as manual observations; redirects to timeline. | All entered fields must be within valid bounds | Staff | `POST /api/v1/patients/:id/vitals` | `REQ-F-009` | `vitals-save-submit-btn` | MVP |

---

## 7. Data Ingestion & Batch Management (`/ingestion`)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-ING-001` | Drag & Drop Area | "Drop Lab Files Here" | Accepts CSV, JSON, and PDF files; computes client SHA-256. | File size $\le 25\text{MB}$; Allowed extensions: `.csv,.json,.pdf` | `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN` | Form State | `REQ-F-017` | `ingestion-dropzone` | MVP |
| `CTL-ING-002` | Button | "Upload & Process Batch" | Uploads file to encrypted storage; triggers background ingestion worker. | Non-empty file; valid SHA-256 | Staff | `POST /api/v1/ingestion/batches` | `REQ-F-017` | `ingestion-upload-submit-btn` | MVP |
| `CTL-ING-003` | Table | "Ingestion Batches Roster" | Renders table of recent upload batches, status, and error counts. | Filterable by status (COMMITTED, QUARANTINED, FAILED) | Staff | `GET /api/v1/ingestion/batches` | `REQ-F-017` | `ingestion-batches-table` | MVP |
| `CTL-ING-004` | Button | "View Quarantine Queue" | Navigates to `/ingestion/batches/:id?view=quarantine` for corrupt rows. | Batch has `quarantined_rows > 0` | Staff | Client Router | `REQ-F-019` | `quarantine-view-btn-{batchId}` | MVP |
| `CTL-ING-005` | Button | "Revert Import (Rollback)" | Executes atomic rollback of batch and deletion of child observations. | Batch committed $<24\text{ hours}$ ago | `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN` | `POST /api/v1/ingestion/batches/:id/rollback` | `REQ-F-018` | `batch-rollback-btn-{batchId}` | MVP |

---

## 8. Duplicate Candidate Queue & Merge (`/duplicates`)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-MRG-001` | Card | "Duplicate Candidate Pair" | Renders side-by-side comparison of Record A and Record B. | Similarity score $\ge 0.70$ | `ROLE_CLINICIAN_RMP`, `ROLE_CLINIC_ADMIN` | `GET /api/v1/patients/duplicates` | `REQ-F-005` | `duplicate-pair-card-{pairId}` | MVP |
| `CTL-MRG-002` | Radio Group | "Select Primary Record" | Clinician chooses which record survives as primary. | Enum: `[RECORD_A, RECORD_B]` | RMP / Admin | Form State | `REQ-F-005` | `merge-primary-select-{pairId}` | MVP |
| `CTL-MRG-003` | Button | "Confirm Merge" | Prompts re-authentication modal; triggers atomic database merge. | Password verification mandatory | RMP / Admin | `POST /api/v1/patients/merge` | `REQ-F-005` | `merge-confirm-btn-{pairId}` | MVP |
| `CTL-MRG-004` | Button | "Mark as Distinct" | Records non-duplicate constraint; dismisses pair from queue. | None | RMP / Admin | `POST /api/v1/patients/duplicates/:id/dismiss` | `REQ-F-005` | `merge-distinct-btn-{pairId}` | MVP |

---

## 9. DPDP Subject Rights & Compliance Center (`/admin/privacy-requests`)

| Control ID | Element Type | Label / Visual | Action / Behavior | Validation & Bounds | Required Permission | API Endpoint | Linked Req | `data-testid` | Release Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| `CTL-DPO-001` | Table | "Subject Requests Queue" | Lists pending DPDP requests (Access, Correction, Erasure) with 72h countdown timer. | Color-coded timer: Green ($>48h$), Amber ($24-48h$), Red ($<24h$) | `ROLE_CLINIC_ADMIN` Only | `GET /api/v1/privacy/requests` | `REQ-F-024` | `dpdp-requests-table` | MVP |
| `CTL-DPO-002` | Button | "Export Subject Data" | Generates password-protected encrypted ZIP containing all records. | Identity verified | Clinic Admin | `POST /api/v1/privacy/requests/:id/export` | `REQ-F-024` | `dpdp-export-btn-{reqId}` | MVP |
| `CTL-DPO-003` | Button | "Execute Erasure" | Pseudonymizes PII while retaining NMC statutory clinical records. | Secondary confirmation | Clinic Admin | `POST /api/v1/privacy/requests/:id/erase` | `REQ-F-024` | `dpdp-erase-btn-{reqId}` | MVP |

---

## 10. Optional & Future Phase Modules (Explicitly Marked)

| Module ID | Module Title | Route | Target User | Rationale for Phased Deferral | Status |
|:---|:---|:---|:---|:---|:---:|
| `MOD-OPT-01` | **Patient Contribution PWA** | `/portal/*` | `ROLE_PATIENT_VIEWER` | Patient self-service portal is a post-MVP roadmap item (Phase 2). MVP focus is strictly clinician-facing outpatient decision support. | **OPTIONAL (Phase 2)** |
| `MOD-OPT-02` | **ABDM Gateway Connector** | `/admin/abdm` | `ROLE_CLINIC_ADMIN` | Direct sandbox M1/M2 gateway certification is scheduled for Phase 2. In MVP, ABHA IDs are captured and stored as metadata. | **OPTIONAL (Phase 2)** |
| `MOD-OPT-03` | **EMR Browser Extension** | Browser Overlay | `ROLE_CLINICIAN_RMP` | Practo / HealthPlix EHR overlay widget deferred to post-MVP commercial integration. | **OPTIONAL (Phase 2)** |
| `MOD-RES-01` | **Track A CGM Continuous Engine**| `/research/cgm`| `ROLE_RESEARCH_STEWARD` | Short-term 15-minute CGM waveform modeling remains segregated in research tier. | **FUTURE (Phase 3+)** |
