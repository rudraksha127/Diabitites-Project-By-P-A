# MIND-DM — Use Case & Workflow Catalog

**Document Identifier:** `V2-P06-UC-01`  
**Version:** 1.0 (Authoritative Specification)  
**Standard Compliance:** ISO/IEC 12207, DPDP Act 2023, ISO 14971, ABDM M1/M2  
**Status:** Approved for System Implementation  

---

## 1. Catalog Overview & Index

This catalog specifies the eleven core end-to-end workflows governing the MIND-DM clinical platform. In accordance with the acceptance gate criteria, every workflow specifies:
1. **Primary & Secondary Actors** (mapped to `V2-P05_ROLE_PERSONA_CATALOG.md`)
2. **Preconditions**
3. **Main Path Execution (Step-by-Step)**
4. **Alternate & Error Paths**
5. **Persistence Model & State Changes**
6. **Audit Trail & Provenance Specification**
7. **Authorization & Access Policies** (mapped to `V2-P05_RBAC_ABAC_MATRIX.md`)
8. **Acceptance Criteria & Verification Gates**

### Workflow Summary Index

| Workflow ID | Title | Primary Actor | Target Boundary | Clinical Impact |
|:---|:---|:---|:---|:---|
| **WF-01** | Clinic & Staff Onboarding | Clinic Admin | Tenant Isolation | Multi-tenant organization provisioning |
| **WF-02** | Patient Registration & Identity Matching | Care Coordinator | Patient Registry | Deterministic & probabilistic duplicate prevention |
| **WF-03** | Consent & Privacy Authorization | Care Coordinator | Consent Ledger | DPDP Act 2023 statutory compliance |
| **WF-04** | Structured Data Import (Batch Ingestion) | Care Coordinator | Ingestion Engine | Atomic batch ingestion with quarantine & rollback |
| **WF-05** | Point-of-Care Manual Entry & Vitals | Care Coordinator | Observation Engine | Rapid transcription with range gating |
| **WF-06** | 5-Tier Medication-Event Capture | Care Coordinator / RMP | Medication Ledger | Brand-to-generic mapping & PDC calculation |
| **WF-07** | Observation Timeline Assembly | System Engine | Visualization Canvas | Temporal normalization & dual representation |
| **WF-08** | Duplicate Candidate Detection & Merge | Clinician RMP / Admin | Patient Registry | Non-destructive clinical record unification |
| **WF-09** | Pre-Consultation Longitudinal Review | Clinician RMP | Review Workspace | 30-second glanceable synthesis & review logging |
| **WF-10** | Clinical Safety Warning & CDS Review | Clinician RMP | CDS Engine | Conformal risk alerts with statutory disclaimer |
| **WF-11** | Audit Ledger, Provenance & Subject Rights | Admin / Research / RMP | Audit Service | DPDP Subject Rights (72h SLA) & Break-Glass |

---

## 2. Detailed Workflow Specifications

### WF-01: Clinic & Staff Onboarding

* **1. Primary Actor:** Clinic Administrator (`ROLE_CLINIC_ADMIN`).  
  **Secondary Actors:** Invited Staff (Clinician RMP, Care Coordinator), Platform Operator (`ROLE_PLATFORM_OPERATOR`).
* **2. Preconditions:**
  - Platform Operator has validated clinic business entity registration (GSTIN / Clinical Establishment Act license).
  - Clinic primary administrator account is provisioned with verified email and phone number.
* **3. Main Path:**
  1. Clinic Admin logs into MIND-DM via time-based one-time password (TOTP) MFA.
  2. Admin navigates to *Clinic Settings* and configures clinic profile (Name, Address, Registration Number, Outpatient Timings, Default Lab Ranges).
  3. Admin enters staff invitation details: Full Name, Professional Registration Number (MCI/NMC registration for RMPs, Nursing Council registration for nurses), Official Email, and Assigned Role (`ROLE_CLINICIAN_RMP` or `ROLE_CARE_COORDINATOR`).
  4. System validates role uniqueness and checks professional council format.
  5. System generates cryptographically signed invitation token (TTL = 48 hours) and dispatches invitation email.
  6. Invited user clicks link, establishes password meeting NIST SP 800-63B standards (min 12 chars, entropy check), and pairs an authenticator app (TOTP MFA).
  7. User accepts Organization Security and Data Protection Policy.
  8. Account transitions to `ACTIVE` state within the clinic tenant.
* **4. Alternate & Error Paths:**
  - *Invalid/Expired Token:* User receives HTTP 400 with message "Invitation expired or invalid. Request a new invite from your clinic administrator."
  - *MCI/NMC ID Format Error:* System blocks submission with inline validation failure.
  - *Compromised Account De-provisioning:* Admin triggers immediate suspension; all active JWT sessions for user are invalidated via Redis token blocklist within $<100\text{ ms}$.
* **5. Persistence:**
  - Tables: `tenants`, `users`, `tenant_memberships`, `user_credentials`.
  - State Transitions: `Membership: PENDING_INVITE -> PENDING_MFA -> ACTIVE -> SUSPENDED`.
* **6. Audit:**
  - Event: `STAFF_INVITED`, `INVITATION_ACCEPTED`, `MFA_ENROLLED`, `MEMBERSHIP_REVOKED`.
  - Logged Metadata: `tenant_id`, `actor_user_id`, `target_user_id`, `role_assigned`, `ip_address`, `user_agent`.
* **7. Authorization:**
  - Enforced by Policy: `POL-ADM-01` (Tenant admin privileges only). Cross-tenant user provisioning is physically denied via RLS.
* **8. Acceptance Criteria:**
  - Tenant database isolation is strictly verified upon creation.
  - No user can access clinical endpoints without verified MFA enrollment (`mfa_verified: true`).

---

### WF-02: Patient Registration & Identity Matching

* **1. Primary Actor:** Care Coordinator (`ROLE_CARE_COORDINATOR`).  
  **Secondary Actors:** Clinician RMP (`ROLE_CLINICIAN_RMP`), Patient.
* **2. Preconditions:**
  - Clinic tenant is active; Care Coordinator is authenticated with valid JWT.
* **3. Main Path:**
  1. Care Coordinator clicks "Register Patient" on clinic intake dashboard.
  2. Intake captures minimal master demographics: Full Name, Year of Birth (or Age in years), Biological Sex, Mobile Phone Number, and Optional ABHA ID (Ayushman Bharat Health Account).
  3. System hashes mobile phone using salted SHA-256 for indexing and privacy preservation:
     $$\text{PhoneHash} = \text{HMAC-SHA256}(\text{Salt}_{\text{tenant}}, \text{CleanMobileNumber})$$
  4. Matching Engine executes deterministic matching:
     - Query 1: Exact `phone_hash` + `year_of_birth` match in current tenant.
     - Query 2: Exact `abha_id` match.
  5. Matching Engine executes probabilistic matching:
     - Normalized Double Metaphone on `full_name` + age $\pm 2$ years.
  6. If matching score $= 0$ (no candidate duplicates), system assigns a new UUIDv4 `patient_id` and records patient master in `ACTIVE` state.
  7. UI presents confirmation badge and redirects to Patient Timeline canvas.
* **4. Alternate & Error Paths:**
  - *Potential Duplicate Found (Match Score $\ge 0.70$):* System halts registration and displays *Duplicate Warning Modal* showing existing patient masked identifier (`P-****1024`, Age 52, Last visit 2026-08-14). Care Coordinator must choose:
    - *Option A (Same Patient):* Attach new encounter to existing record.
    - *Option B (Distinct Patient):* Enter explicit override rationale (e.g., "Family member sharing mobile number"). System proceeds with registration and flags `shared_contact: true`.
  - *Invalid Mobile Format:* Non-Indian 10-digit mobile number triggers client-side and server-side validation error.
* **5. Persistence:**
  - Tables: `patients`, `patient_identifiers`, `duplicate_candidates`.
  - State Transitions: `Patient: DRAFT -> ACTIVE -> MERGED`.
* **6. Audit:**
  - Event: `PATIENT_REGISTERED`, `DUPLICATE_CHECK_EVALUATED`, `DUPLICATE_OVERRIDE_RECORDED`.
  - Logged Metadata: `tenant_id`, `patient_id`, `match_score`, `duplicate_override_reason`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-PAT-01` (`ROLE_CARE_COORDINATOR` and `ROLE_CLINICIAN_RMP` permitted to register).
* **8. Acceptance Criteria:**
  - Deterministic duplicate check completes in $<150\text{ ms}$.
  - Raw phone numbers are never stored in unencrypted form in research-facing tables.

---

### WF-03: Consent & Privacy Authorization

* **1. Primary Actor:** Care Coordinator (`ROLE_CARE_COORDINATOR`).  
  **Secondary Actors:** Patient, Clinician RMP.
* **2. Preconditions:**
  - Patient record is registered in `ACTIVE` state.
  - Notice conforms to DPDP Act 2023 Section 5 (Notice in clear language, specifying distinct purposes).
* **3. Main Path:**
  1. Care Coordinator initiates the Consent Capture module during intake.
  2. System presents patient with three distinct, granular consent choices (no bundled consent):
     - **Purpose A (Clinical Care):** Processing laboratory and prescription records for direct outpatient treatment (Mandatory for clinical use).
     - **Purpose B (Follow-up Reminders):** Automated SMS/WhatsApp notification for quarterly HbA1c testing (Optional).
     - **Purpose C (De-identified Research):** Inclusion of de-identified longitudinal trajectory in statistical diabetes research (Optional).
  3. Patient confirms consent choices verbally or via physical sign-off / OTP confirmation.
  4. Care Coordinator records consent grant, capturing: Purpose list, Consent Mode (`PHYSICAL_FORM` / `DIGITAL_OTP`), Language presented (English / Hindi / Regional), and Expiry Timestamp (default: 36 months).
  5. System generates cryptographic consent artifact hash:
     $$\text{ConsentHash} = \text{SHA256}(\text{patient\_id} \parallel \text{purposes} \parallel \text{timestamp} \parallel \text{actor\_id})$$
  6. Consent status transitions to `CONSENT_ACTIVE`.
* **4. Alternate & Error Paths:**
  - *Consent Refusal for Purpose C (Research):* System sets `consent_research = FALSE`. De-identification export pipelines strictly exclude this patient's data.
  - *Consent Revocation Request (DPDP Section 6):* Patient requests consent withdrawal. Care Coordinator logs revocation. System immediately stops automated follow-ups and flags historical research data as `REVOKED_DELETION_PENDING`.
* **5. Persistence:**
  - Tables: `patient_consents`, `consent_history`.
  - State Transitions: `Consent: PENDING -> ACTIVE -> EXPIRED -> REVOKED`.
* **6. Audit:**
  - Event: `CONSENT_GRANTED`, `CONSENT_MODIFIED`, `CONSENT_REVOKED`.
  - Logged Metadata: `tenant_id`, `patient_id`, `purposes_granted`, `consent_hash`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-CON-01`. Revocation can be initiated by Care Coordinator, Clinician, or Admin.
* **8. Acceptance Criteria:**
  - Bundled consent is architecturally prevented (each purpose has separate boolean flag).
  - Research pipeline ETL query enforces `WHERE consent_research IS TRUE`.

---

### WF-04: Structured Data Import (Batch Ingestion)

* **1. Primary Actor:** Care Coordinator (`ROLE_CARE_COORDINATOR`).  
  **Secondary Actors:** Clinic Admin (`ROLE_CLINIC_ADMIN`), Background Ingestion Worker.
* **2. Preconditions:**
  - Source data file exists in supported format (CSV, JSON, standardized Lab PDF).
  - Target patient is identified or file contains valid patient linkage metadata.
* **3. Main Path:**
  1. Care Coordinator drags and drops laboratory export file into the *Data Ingestion Hub*.
  2. System calculates file SHA-256 checksum and uploads file to tenant-isolated staging object storage.
  3. System initializes an ingestion batch record in `STAGING` state within a database transaction.
  4. Ingestion Worker parses file rows against canonical schema contracts:
     - Extracts: Test Name, Result Value, Unit, Reference Range, Collection Timestamp, Reporting Timestamp, Laboratory Name.
  5. Schema & Boundary Validator evaluates each record:
     - Differentiates collection vs reporting time.
     - Validates physiological plausibility (e.g., $10 \le \text{Glucose} \le 1500\text{ mg/dL}$).
     - Executes unit normalization (e.g., converts $\text{mmol/L} \to \text{mg/dL}$ by multiplying by $18.0182$).
  6. If all rows pass validation:
     - Normalized observations are committed to `observations` table with foreign key `batch_id`.
     - Ingestion batch status transitions to `COMMITTED`.
     - Patient longitudinal timeline is updated in real time.
  7. UI displays green completion badge: "Successfully imported 18 lab observations."
* **4. Alternate & Error Paths:**
  - *Quarantine Path (Corrupt or Out-of-Range Rows):* If $\ge 1$ rows fail validation (e.g., missing collection date, unrecognized unit "mg%"):
    - Valid rows are staged; invalid rows are written to `quarantined_observations` with exact error codes.
    - Batch transitions to `PARTIALLY_QUARANTINED`.
    - Care Coordinator is presented with *Quarantine Resolution Queue* to manually map or reject corrupt rows.
  - *Fatal Schema Mismatch:* If entire file format is unrecognized:
    - Entire transaction aborts; zero rows are written to `observations`.
    - Batch transitions to `FAILED`. File is retained in quarantine storage for audit.
  - *Batch Rollback (User Triggered):* Care Coordinator discovers wrong file was uploaded. Clicks "Revert Import" within 24 hours. System executes atomic cascading deletion of all observations linked to `batch_id`.
* **5. Persistence:**
  - Tables: `ingestion_batches`, `observations`, `quarantined_observations`, `raw_import_files`.
  - State Transitions: `Batch: STAGED -> VALIDATING -> COMMITTED | PARTIALLY_QUARANTINED -> REVERTED | FAILED`.
* **6. Audit:**
  - Event: `BATCH_UPLOADED`, `BATCH_VALIDATED`, `BATCH_COMMITTED`, `BATCH_QUARANTINED`, `BATCH_REVERTED`.
  - Logged Metadata: `tenant_id`, `batch_id`, `file_sha256`, `rows_total`, `rows_committed`, `rows_quarantined`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-ING-01`. Revert permission restricted to Care Coordinator and Clinic Admin.
* **8. Acceptance Criteria:**
  - Ingestion of 500 rows completes in $<3.0\text{ seconds}$.
  - Rollback leaves zero orphaned observation records.

---

### WF-05: Point-of-Care Manual Entry & Vitals

* **1. Primary Actor:** Care Coordinator / Clinic Nurse (`ROLE_CARE_COORDINATOR`).  
  **Secondary Actors:** Clinician RMP (`ROLE_CLINICIAN_RMP`).
* **2. Preconditions:**
  - Patient is checked in for an outpatient visit.
* **3. Main Path:**
  1. Care Coordinator opens patient *Point-of-Care Intake Form*.
  2. Form presents streamlined fields:
     - Systolic & Diastolic Blood Pressure (mmHg).
     - Body Weight (kg) and Height (cm) $\to$ system auto-computes BMI:
       $$\text{BMI} = \frac{\text{Weight (kg)}}{\left(\frac{\text{Height (cm)}}{100}\right)^2}$$
     - Random / Fasting Capillary Glucose (mg/dL) via clinic glucometer.
     - Measurement Timestamp (defaults to current server timestamp).
  3. Inline validation ensures values fall within physiological bounds:
     - Systolic BP: $60 \le \text{SBP} \le 260\text{ mmHg}$.
     - Diastolic BP: $40 \le \text{DBP} \le 160\text{ mmHg}$.
     - Capillary Glucose: $20 \le \text{Glucose} \le 800\text{ mg/dL}$.
  4. Care Coordinator clicks "Save Vitals".
  5. Observations are committed as Tier 3 manual observations with `source_type = 'POINT_OF_CARE_MANUAL'`.
  6. Data immediately populates the Clinician Review Workspace.
* **4. Alternate & Error Paths:**
  - *Extreme Plausible Warning:* If Systolic BP $>180\text{ mmHg}$ or Capillary Glucose $<50\text{ mg/dL}$:
    - Form displays yellow confirmation alert: *"Critical Value Entered. Please re-check measurement and confirm."*
    - User must check "Confirmed re-measurement" before save is enabled.
  - *Duplicate Entry Within 5 Minutes:* System detects duplicate timestamp/value combination; prompts: "Vitals already recorded 2 mins ago. Update existing or record as new?"
* **5. Persistence:**
  - Tables: `observations`, `encounters`.
  - State Transitions: `Observation: RECORDED -> COMMITTED`.
* **6. Audit:**
  - Event: `VITALS_RECORDED`, `CRITICAL_VITALS_CONFIRMED`.
  - Logged Metadata: `tenant_id`, `patient_id`, `observation_types`, `is_critical`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-OBS-01` (`ROLE_CARE_COORDINATOR` and `ROLE_CLINICIAN_RMP`).
* **8. Acceptance Criteria:**
  - BMI is calculated with precision of 1 decimal place.
  - Entry latency from click to database commit is $<100\text{ ms}$.

---

### WF-06: 5-Tier Medication-Event Capture

* **1. Primary Actor:** Care Coordinator (`ROLE_CARE_COORDINATOR`) or Clinician RMP (`ROLE_CLINICIAN_RMP`).  
  **Secondary Actors:** Patient.
* **2. Preconditions:**
  - Patient record is loaded.
  - Medication database contains active Indian commercial brands mapped to standardized RxNorm / generic ingredients.
* **3. Main Path:**
  1. Actor opens *Medication Ledger Entry* modal.
  2. Actor selects mandatory **Event Tier** from the 5-tier semantic hierarchy:
     - Tier 1: `PRESCRIPTION_ORDER` (Physician recommendation from external or previous slip).
     - Tier 2: `DISPENSING_REFILL` (Pharmacy invoice / strip count / days supply).
     - Tier 3: `CLINICAL_ADMINISTRATION` (Dose observed in clinic).
     - Tier 4: `PATIENT_SELF_REPORT` (Patient verbal recall of current daily intake).
     - Tier 5: `VERIFIED_INGESTION` (Digital smart blister pack or sensor log).
  3. Actor types commercial brand or generic name (e.g., "Galvus Met 50/500").
  4. Auto-complete suggests harmonized concept:
     - *Brand:* Galvus Met 50mg/500mg
     - *Generic Components:* Vildagliptin 50 mg + Metformin Hydrochloride 500 mg
     - *Pharmacological Class:* DPP-4 inhibitor + Biguanide
  5. Actor specifies dose frequency (e.g., "1 tablet twice daily with meals"), start date, and days of supply.
  6. If Tier 2 (`DISPENSING_REFILL`) is selected, system computes Proportion of Days Covered (PDC):
     $$\text{PDC} = \frac{\text{Days with Available Supply in Window}}{\text{Total Days in Observation Window (e.g. 90, 180)}}$$
  7. Record is saved to `medication_events` table with explicit tier tagging.
  8. Medication ledger UI updates displaying dual views: Prescribed Regimen vs Actual Refill Coverage.
* **4. Alternate & Error Paths:**
  - *Unrecognized Brand Name:* If actor enters novel or regional brand not in database:
    - System allows entry under `UNMAPPED_BRAND` flag.
    - Prompts user to manually enter active generic ingredient and strength.
    - System queues brand for asynchronous clinical terminology curation.
  - *Conflicting Dosing Report:* Patient self-report contradicts hospital prescription (e.g., prescribed twice daily, but patient self-reports taking once daily due to GI upset):
    - System preserves BOTH records independently without overwriting.
    - UI flags a **Therapy Discordance Indicator** for the physician review.
* **5. Persistence:**
  - Tables: `medication_events`, `medication_concepts`, `adherence_metrics`.
  - State Transitions: `MedicationEvent: LOGGED -> ACTIVE -> DISCONTINUED | SUPERSEDED`.
* **6. Audit:**
  - Event: `MEDICATION_EVENT_LOGGED`, `MEDICATION_DISCORDANCE_FLAGGED`.
  - Logged Metadata: `tenant_id`, `patient_id`, `event_tier`, `concept_id`, `days_supply`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-MED-01`. Care Coordinators may record Tier 2, 4, 5. Clinician RMP may record all tiers and update therapy plans.
* **8. Acceptance Criteria:**
  - Prescriptions and dispensing events are stored in separate immutable rows (never conflated).
  - PDC metric calculation excludes periods where dispensing data is absent (does not fabricate 0% or 100%).

---

### WF-07: Observation Timeline Assembly

* **1. Primary Actor:** Platform Core Engine (Automated Background / Query Pipeline).  
  **Secondary Actors:** Clinician RMP (`ROLE_CLINICIAN_RMP`).
* **2. Preconditions:**
  - Observations and medication events exist for requested `patient_id`.
* **3. Main Path:**
  1. Frontend client issues request: `GET /api/v1/patients/{patient_id}/timeline?window_months=24`.
  2. API Gateway validates JWT and verifies tenant RLS context.
  3. Timeline Assembly Engine queries:
     - Canonical laboratory observations (HbA1c, Fasting Glucose, Postprandial Glucose, Serum Creatinine, eGFR, Urine ACR).
     - Point-of-care vitals (Systolic BP, Diastolic BP, Weight, BMI).
     - Active and historical medication events with tier tags.
  4. Engine applies temporal normalization:
     - Sorts all events strictly by `specimen_collection_time` (or measurement time).
     - Reconciles timezone offsets to Asia/Kolkata (`UTC+05:30`).
  5. Engine calculates glanceable summary indicators:
     - Baseline HbA1c vs Latest HbA1c delta ($\Delta \text{HbA1c}$).
     - Estimated Glomerular Filtration Rate (eGFR) slope via CKD-EPI 2021 equation over 24 months.
     - Mean Systolic BP over past 90 days.
     - 180-day Proportion of Days Covered (PDC) for current oral hypoglycemic agents.
  6. Response is packaged with dual value representations (canonical SI + raw lab original) and cryptographic provenance hashes.
  7. Client renders responsive multi-track SVG/Canvas timeline in $<1.5\text{ seconds}$.
* **4. Alternate & Error Paths:**
  - *Missing Collection Timestamp:* If historical lab record only has reporting date, engine uses reporting date with explicit quality badge `FLAG_REPORTING_TIME_SUBSTITUTED`.
  - *Data Sparsity (< 2 observations in 24 months):* Engine displays timeline with "Sparse Data" notice and disables slope regression calculation.
* **5. Persistence:**
  - Read-heavy query path. Uses Redis cache for assembled timeline JSON with cache invalidation triggered on new observation/medication write.
* **6. Audit:**
  - Event: `TIMELINE_VIEWED`.
  - Logged Metadata: `tenant_id`, `patient_id`, `window_months`, `actor_user_id`, `latency_ms`.
* **7. Authorization:**
  - Enforced by Policy: `POL-PAT-02` (Clinician RMP and Care Coordinator within same tenant).
* **8. Acceptance Criteria:**
  - Assembly and delivery latency ($p95$) is $<250\text{ ms}$ for 24-month longitudinal profile.
  - Every timeline node includes clickable provenance metadata.

---

### WF-08: Duplicate Candidate Detection & Merge

* **1. Primary Actor:** Clinician RMP (`ROLE_CLINICIAN_RMP`) or Clinic Admin (`ROLE_CLINICIAN_ADMIN`).  
  **Secondary Actors:** Care Coordinator (`ROLE_CARE_COORDINATOR`).
* **2. Preconditions:**
  - Duplicate detection engine has flagged two patient records with similarity score $\ge 0.75$, OR staff manually requests merge review.
* **3. Main Path:**
  1. User navigates to *Duplicate Resolution Queue*.
  2. UI displays side-by-side comparison of Candidate Record A (Target / Primary) and Candidate Record B (Source / Duplicate):
     - Demographics (Name, Age, Sex, Phone Hash, ABHA ID).
     - Observation counts (e.g., Record A: 14 labs; Record B: 3 labs).
     - Medication histories and date ranges.
  3. Clinician reviews records and verifies clinical identity continuity.
  4. Clinician selects **Primary Record** (surviving record) and clicks "Confirm Merge".
  5. System prompts for mandatory re-authentication (password confirmation) to prevent accidental execution.
  6. Atomic Database Transaction executes:
     - Updates foreign key references: all observations, medication events, encounters, and documents from Record B are re-linked to Record A.
     - Sets Record B status to `MERGED` with pointer `merged_into_id = Record A`.
     - Creates non-destructive alias entry in `patient_aliases` to ensure legacy identifiers still resolve to Record A.
  7. Transaction commits; audit ledger logs full merge manifest.
  8. UI confirms: "Merge complete. Record B consolidated into Record A."
* **4. Alternate & Error Paths:**
  - *Disputed Duplicate (False Positive):* Clinician determines records are two distinct individuals (e.g., twins or unrelated patients sharing family phone). Clinician clicks "Mark as Distinct". System records permanent non-duplicate constraint between Record A and B; never flags them again.
  - *Concurrent Modification:* If another user modifies Record B during review, merge transaction detects optimistic concurrency lock conflict and aborts safely.
* **5. Persistence:**
  - Tables: `patients`, `patient_aliases`, `patient_merge_events`, `observations`.
  - State Transitions: `Record A: ACTIVE (updated)`. `Record B: ACTIVE -> MERGED`.
* **6. Audit:**
  - Event: `PATIENTS_MERGED`, `PATIENTS_MARKED_DISTINCT`.
  - Logged Metadata: `tenant_id`, `primary_patient_id`, `secondary_patient_id`, `records_relinked_count`, `actor_user_id`, `auth_verification_method`.
* **7. Authorization:**
  - Enforced by Policy: `POL-MRG-01`. Care Coordinators can only propose; Clinician RMP or Clinic Admin must authorize merge.
* **8. Acceptance Criteria:**
  - Merge is 100% atomic (no partial re-linking under failure).
  - Merged record history is completely reversible via audit log reconstruction.

---

### WF-09: Pre-Consultation Longitudinal Review

* **1. Primary Actor:** Clinician RMP (`ROLE_CLINICIAN_RMP`).  
  **Secondary Actors:** Patient.
* **2. Preconditions:**
  - Patient is in clinic consultation room; Clinician is authenticated.
* **3. Main Path:**
  1. Clinician selects patient from outpatient appointment queue.
  2. MIND-DM renders *Glanceable Longitudinal Summary* in $<1.5\text{ seconds}$:
     - **Card 1 (Glycemic Control):** Latest HbA1c (e.g., $8.4\%$) with 24-month trendline and velocity.
     - **Card 2 (Renal Stability):** Current eGFR ($64\text{ mL/min/1.73m}^2$) with CKD staging and 2-year trajectory.
     - **Card 3 (Medication & Adherence):** Active therapies (Metformin 1000mg BD + Glimepiride 2mg OD) alongside 180-day PDC badge ($68\%$ — Refill Gap detected).
     - **Card 4 (Safety Context):** Absence of acute hypo alerts; latest BP $138/84\text{ mmHg}$.
  3. Clinician clicks on a suspicious HbA1c spike on the timeline:
     - Popover modal opens showing raw lab PDF excerpt, reporting lab name ("Dr. Lal PathLabs"), collection date, and raw value.
  4. Clinician engages patient in focused consultation addressing identified refill gaps.
  5. Clinician opens *Consultation Documentation Pane*:
     - Selects clinical impression (e.g., "Sub-optimal control secondary to medication non-adherence").
     - Records updated therapy advice.
     - Orders next quarterly review (HbA1c in 90 days).
  6. Clinician signs encounter note with single click.
* **4. Alternate & Error Paths:**
  - *Data Ambiguity:* Clinician spots contradictory lab value; clicks "Flag for Lab Reconciliation". Care coordinator is notified to obtain fresh printout from lab.
  - *Emergency Finding (e.g., eGFR sudden drop $>30\%$):* System highlights renal alert badge in red; prompts clinician to review potential drug-induced nephrotoxicity.
* **5. Persistence:**
  - Tables: `encounters`, `clinical_review_notes`, `orders`.
  - State Transitions: `Encounter: SCHEDULED -> IN_CONSULTATION -> COMPLETED -> SIGNED`.
* **6. Audit:**
  - Event: `ENCOUNTER_REVIEW_OPENED`, `PROVENANCE_INSPECTED`, `ENCOUNTER_SIGNED`.
  - Logged Metadata: `tenant_id`, `patient_id`, `encounter_id`, `review_duration_seconds`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-CLN-01` (`ROLE_CLINICIAN_RMP` only).
* **8. Acceptance Criteria:**
  - Consultation summary loads in $\le 1.5\text{ seconds}$ on standard broadband.
  - One-click provenance opens without full page reload.

---

### WF-10: Clinical Safety Warning & CDS Review

* **1. Primary Actor:** Clinician RMP (`ROLE_CLINICIAN_RMP`).  
  **Secondary Actors:** Calibrated CDS Engine.
* **2. Preconditions:**
  - System is operating in authorized Tier 2 (Assistive Non-Device CDS) mode.
  - Patient has sufficient historical observations meeting conformal data sufficiency criteria ($\ge 2$ HbA1c values in 12 months).
* **3. Main Path:**
  1. Upon timeline load, CDS Engine evaluates deterioration risk based on conformal prediction model:
     - Predicted 90-day trajectory: HbA1c projected to reach $[8.6\%, 9.3\%]$ with $90\%$ confidence interval.
  2. System renders *Assistive Risk Warning Card* styled with subtle amber border:
     - **Header:** "Glycemic Trajectory Notice (Assistive CDS)"
     - **Conformal Interval:** Projected 90-Day HbA1c: $8.9\%$ (90% CI: $8.6\% - 9.3\%$).
     - **Contributing Factors:** Persistent refill gap (PDC 62%) + upward baseline drift.
     - **Mandatory Statutory Disclaimer:** *"Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device."*
  3. Clinician inspects warning context and prediction explanation factors.
  4. Clinician takes clinical action (e.g., intensifies lifestyle counseling or adjusts regimen).
  5. Clinician clicks "Acknowledge Warning" with optional review comment.
* **4. Alternate & Error Paths:**
  - *Insufficient Data for Model Inference:* If patient has $<2$ HbA1c values or long data gaps ($>18$ months):
    - System explicitly ABSTAINS from generating prediction.
    - Card displays: *"Prediction Abstained: Insufficient longitudinal laboratory history."*
  - *Research / Shadow Mode Active:* If model is in Tier 1 (Shadow-Mode):
    - Prediction is computed and logged to `shadow_model_inferences` table.
    - **Zero CDS cards are rendered to the clinical UI** (completely invisible to doctor).
* **5. Persistence:**
  - Tables: `cds_warnings`, `cds_acknowledgments`, `model_inferences`.
  - State Transitions: `Warning: GENERATED -> DISPLAYED -> ACKNOWLEDGED | DISMISSED`.
* **6. Audit:**
  - Event: `CDS_WARNING_RENDERED`, `CDS_WARNING_ACKNOWLEDGED`, `CDS_WARNING_DISMISSED`.
  - Logged Metadata: `tenant_id`, `patient_id`, `model_version`, `predicted_point`, `conformal_interval_lower`, `conformal_interval_upper`, `coverage_guarantee`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-CDS-01` (`ROLE_CLINICIAN_RMP` only).
* **8. Acceptance Criteria:**
  - Statutory non-device disclaimer is permanently visible and cannot be hidden via CSS.
  - System never outputs directive commands ("Prescribe X", "Titrate Insulin").

---

### WF-11: Audit Ledger, Provenance & Subject Rights

* **1. Primary Actor:** Clinic Administrator (`ROLE_CLINIC_ADMIN`) / Data Protection Officer.  
  **Secondary Actors:** Research Steward (`ROLE_RESEARCH_STEWARD`), Platform Operator (`ROLE_PLATFORM_OPERATOR`), Patient.
* **2. Preconditions:**
  - Valid administrative session or authenticated DPDP Subject Rights API invocation.
* **3. Main Path (Dual Sub-Workflows):**
  - **Sub-Path A: Audit Log Inspection & Provenance Verification:**
    1. Admin navigates to *Security & Compliance Center*.
    2. Admin queries audit events filtered by `patient_id`, `actor_id`, `date_range`, or `event_type`.
    3. System verifies HMAC cryptographic chaining across audit blocks:
       $$\text{BlockHash}_n = \text{SHA256}(\text{BlockHash}_{n-1} \parallel \text{EventPayload}_n \parallel \text{Timestamp}_n)$$
    4. UI displays tamper-evident verification badge: "Audit Ledger Chaining: 100% Verified."
  - **Sub-Path B: DPDP Data Subject Rights Execution (72-hour SLA):**
    1. Patient submits statutory request: Right to Access (Summary of Processing) or Right to Erasure.
    2. Admin reviews and validates patient identity.
    3. For *Right to Access:* System generates password-protected, encrypted PDF/ZIP export containing all clinical observations, medication logs, and processing activity.
    4. For *Right to Erasure:* System triggers cryptographic pseudonymization / permanent anonymization of personal identifiers while preserving statutory clinical records required under Indian Medical Council Regulations 2002 (3-year record retention rule).
* **4. Alternate & Error Paths:**
  - *Audit Tamper Detection:* If an unauthorized direct database edit breaks cryptographic hash chaining, system raises critical SIEM alert and locks administrative export functions.
  - *Break-Glass Production Audit:* When a platform operator uses break-glass access, full keystroke/query logs are deposited in `break_glass_audit_vault` and flagged for mandatory admin review.
* **5. Persistence:**
  - Tables: `audit_events`, `audit_blocks`, `subject_rights_requests`.
  - State Transitions: `SubjectRequest: RECEIVED -> UNDER_REVIEW -> FULFILLED -> REJECTED`.
* **6. Audit:**
  - Event: `AUDIT_LOG_EXPORTED`, `TAMPER_CHECK_EXECUTED`, `SUBJECT_RIGHT_FULFILLED`.
  - Logged Metadata: `tenant_id`, `request_id`, `action_type`, `records_affected`, `actor_user_id`.
* **7. Authorization:**
  - Enforced by Policy: `POL-AUD-01` (Clinic Admin, DPO, Platform Operator).
* **8. Acceptance Criteria:**
  - Audit logs are immutable (PostgreSQL append-only table with revoked `UPDATE` and `DELETE` grants).
  - Subject rights export executes within the statutory 72-hour window.

---

## 3. Workflow Requirement Traceability Matrix

| Workflow ID | Covered Functional PRD Requirements | Covered NFRs | Enforced Policies |
|:---|:---|:---|:---|
| **WF-01** | `REQ-F-001`, `REQ-F-002`, `REQ-F-003` | `REQ-NF-001`, `REQ-NF-002` | `POL-ADM-01`, `POL-AUT-01` |
| **WF-02** | `REQ-F-004`, `REQ-F-005`, `REQ-F-006` | `REQ-NF-004` | `POL-PAT-01` |
| **WF-03** | `REQ-F-006`, `REQ-F-024` | `REQ-NF-001` | `POL-CON-01` |
| **WF-04** | `REQ-F-007`, `REQ-F-008`, `REQ-F-009`, `REQ-F-017`, `REQ-F-018`, `REQ-F-019` | `REQ-NF-005`, `REQ-NF-007` | `POL-ING-01` |
| **WF-05** | `REQ-F-007`, `REQ-F-009` | `REQ-NF-004` | `POL-OBS-01` |
| **WF-06** | `REQ-F-010`, `REQ-F-011`, `REQ-F-012` | `REQ-NF-007` | `POL-MED-01` |
| **WF-07** | `REQ-F-007`, `REQ-F-008`, `REQ-F-013`, `REQ-F-014`, `REQ-F-015` | `REQ-NF-003`, `REQ-NF-004` | `POL-PAT-02` |
| **WF-08** | `REQ-F-005`, `REQ-F-023` | `REQ-NF-005` | `POL-MRG-01` |
| **WF-09** | `REQ-F-013`, `REQ-F-014`, `REQ-F-015`, `REQ-F-016` | `REQ-NF-003`, `REQ-NF-006` | `POL-CLN-01` |
| **WF-10** | `REQ-F-020`, `REQ-F-021`, `REQ-F-022` | `REQ-NF-006` | `POL-CDS-01` |
| **WF-11** | `REQ-F-023`, `REQ-F-024` | `REQ-NF-001`, `REQ-NF-002` | `POL-AUD-01` |
