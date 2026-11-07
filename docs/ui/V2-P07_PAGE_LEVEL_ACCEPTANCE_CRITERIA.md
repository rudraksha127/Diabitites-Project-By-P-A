# MIND-DM — Page-Level Acceptance Criteria & UI States

**Document Identifier:** `V2-P07-AC-01`  
**Version:** 1.0 (Authoritative Page Verification Criteria)  
**Standard Compliance:** ISO/IEC 12207, WCAG 2.2 Level AA  
**Status:** Approved for Frontend Implementation  

---

## 1. Acceptance Criteria Framework & The Four Core States

Every page, view, and modal in MIND-DM must provide deterministic visual and functional behavior across **four mandatory operational states**:
1. **Empty State:** Clean, reassuring, and actionable UI when zero records exist. Must provide an explicit primary CTA (e.g. "+ Register Patient") rather than a blank canvas.
2. **Loading / Skeleton State:** Content-preserving shimmering skeleton placeholders preventing layout shifts (CLS $<0.1$). All submission controls are disabled to prevent double clicks.
3. **Error State:** Human-readable error banner adhering to RFC 7807 with an actionable resolution CTA, a "Retry" button, and a tracking correlation ID. Stack traces and raw SQL exceptions are strictly prohibited.
4. **Populated / Interactive State:** High-density, glanceable clinical presentation satisfying sub-second render targets and WCAG 2.2 AA contrast rules.

---

## 2. Page-by-Page Acceptance Criteria

### 2.1 Page: Patient Master Directory (`/patients`)

#### State Specifications
- **Empty State:**
  - Visual: Friendly illustration of an empty clinical clipboard with header *"No Patients Registered Yet"*.
  - Guidance: *"Start by registering your first patient or importing records from external laboratory files."*
  - Action CTA: Prominent green button: `[+ Register Patient]`, navigating to `/patients/new`.
- **Loading State:**
  - Renders 8 shimmering skeleton table rows mimicking table headers: Name, Age, Sex, Phone Hash, Latest Visit, HbA1c Badge.
  - Search input is disabled with pulsing placeholder: *"Loading patient directory..."*
- **Error State:**
  - Renders red error card: *"Unable to load patient directory. (Error: ERR_NET_TIMEOUT, Correlation ID: req_981a)"*.
  - Action CTA: `[Retry Connection]` button with exponential backoff indicator.
- **Populated State:**
  - Displays paginated table (25 rows per page) sorted by Latest Visit by default.
  - HbA1c values are styled with dual units: e.g., `8.4 % (68 mmol/mol)`.
  - Renal warning icon renders next to patient if eGFR $<60\text{ mL/min/1.73m}^2$.
  - Clicking any row navigates to `/patients/:id/timeline` in $<200\text{ ms}$.

#### Automated Acceptance Criteria (Gherkin Format)
```gherkin
Scenario: Searching for an existing patient
  Given the Care Coordinator is authenticated on "/patients"
  When the user types "Ananya" into "data-testid=patient-roster-filter-input"
  Then the table filters to show only matching patients within 250ms
  And the search query is preserved in URL query parameter "?search=Ananya"

Scenario: Handling network failure gracefully
  Given the network fails with HTTP 500 on "/api/v1/patients"
  Then the page renders "data-testid=error-state-card"
  And displays an actionable "Retry" button
  And no raw database or backend error traces are visible
```

---

### 2.2 Page: Longitudinal Patient Workspace (`/patients/:id/timeline`)

#### State Specifications
- **Empty State (New Patient without Lab History):**
  - Displays patient demographics header (Name, Age, Sex, Masked Phone).
  - Timeline Canvas renders neutral guide banner: *"No historical laboratory observations or medications logged for this patient."*
  - Action CTAs: Two side-by-side buttons:
    1. `[+ Upload Lab PDF/CSV]` (navigates to `/ingestion`)
    2. `[+ Record Point-of-Care Vitals]` (opens vitals modal)
- **Loading State:**
  - Glanceable summary metric cards display pulsing shimmer boxes ($180 \times 80\text{ px}$).
  - Longitudinal Canvas renders subtle SVG grid skeleton.
  - Cumulative Layout Shift (CLS) during hydration must be $<0.05$.
- **Error State:**
  - If timeline query fails (e.g. HTTP 403 Cross-Tenant Attempt):
    - Replaces workspace with error shield: *"Access Denied: Record belongs to another organization or does not exist."*
    - Automatically logs security alert and provides button: `[Return to Patient Roster]`.
- **Populated State:**
  - **Performance:** Initial Meaningful Paint renders in $<1.5\text{ seconds}$ on 4G network; full interactive canvas in $<2.5\text{ seconds}$.
  - **Glanceable Summary Header:** Displays 4 cards (Latest HbA1c + $\Delta$, eGFR + slope, BP + 90d mean, 180d PDC Adherence Badge).
  - **Interactive Trajectory:** Users can hover over any point to inspect exact collection date, canonical SI value, and lab name.
  - **Click-to-Provenance:** Clicking any data point opens the Provenance Popover in $<100\text{ ms}$ showing raw laboratory PDF excerpt.
  - **Regulatory Banner:** Persistent footer displays: *"Informational Decision Support Only. Treat the Patient, Not the Prediction."*

#### Automated Acceptance Criteria
```gherkin
Scenario: Inspecting provenance of an anomalous laboratory observation
  Given the Clinician is viewing patient "P-402" timeline
  When the user clicks on observation node "data-testid=obs-node-obs-892"
  Then a popover modal appears with "data-testid=provenance-popover-modal"
  And displays the raw lab name "Dr. Lal PathLabs"
  And displays the un-transformed value "10.2 %"
  And displays the original specimen collection date
  And does not trigger a full page reload
```

---

### 2.3 Modal / Page: Point-of-Care Vitals Intake (`/patients/:id/vitals/new`)

#### State Specifications
- **Empty State:**
  - Form fields default to empty with placeholder units: `mmHg`, `kg`, `cm`, `mg/dL`.
  - Date/Time defaults to current local browser timestamp (`Asia/Kolkata`).
  - Submit button `[Save Vitals]` is disabled until at least BP or Glucose is entered.
- **Loading State (Saving):**
  - Submit button displays spinning spinner and text: *"Saving observations..."*
  - All form input fields are locked (`disabled=true`) to prevent race conditions.
- **Error State (Validation Failures):**
  - **Inline Red Errors:** Triggered on physiologically impossible inputs:
    - Diastolic $\ge$ Systolic BP: *"Systolic BP must exceed Diastolic BP by at least 10 mmHg."*
    - Glucose $<10$ or $>1500$: *"Value outside physiological limits (10 - 1500 mg/dL)."*
  - **Critical Warning (Yellow Banner):** Triggered on extreme plausible values (e.g., SBP $>180$ or Glucose $<50$):
    - Displays amber modal: *"Critical Value Detected. Confirm re-measurement before saving."*
    - User must check: *"I have re-checked this value"* before submit unlocks.
- **Populated State (After Save):**
  - Upon successful commit, form closes immediately.
  - User is redirected to `/patients/:id/timeline` with an ephemeral green toast notification: *"Vitals recorded successfully."*

#### Automated Acceptance Criteria
```gherkin
Scenario: Enforcing physiological range bounds on vitals entry
  Given the Care Coordinator is on the vitals intake form
  When the user enters SBP "280" and DBP "80"
  Then the input shows an inline error "Maximum plausible systolic BP is 260 mmHg"
  And the "Save Vitals" button remains disabled
```

---

### 2.4 Page: Batch Ingestion & Quarantine Hub (`/ingestion`)

#### State Specifications
- **Empty State:**
  - Drag-and-drop zone renders prominent dashed border with cloud upload icon.
  - Text: *"Drag and drop laboratory export files (.csv, .json, .pdf) here, or browse files."*
  - Table of recent batches shows: *"No files uploaded in the past 30 days."*
- **Loading State:**
  - Progress bar shows file upload percentage $(0\% \to 100\%)$.
  - After upload, displays status: *"Ingestion worker validating rows against canonical schema..."*
- **Error State (Batch Failed):**
  - If file format is corrupt or missing headers, batch status updates to `FAILED`.
  - Renders red badge and error summary: *"File missing required columns: 'Test Name', 'Result'. Zero records imported."*
  - Provides button: `[Download Sample CSV Template]`.
- **Partially Quarantined State:**
  - If 48 of 50 rows pass, batch status displays yellow badge: `PARTIALLY_QUARANTINED (48 Clean, 2 Quarantined)`.
  - Displays button: `[Open Quarantine Queue]`.
  - Quarantined table highlights faulty cells in red with tooltip explaining failure reason (e.g. *"Unrecognized unit: mg%"*).
- **Rollback Interaction:**
  - Clean or quarantined batch displays `[Revert Import]` button active for 24 hours.
  - Clicking rollback prompts confirmation dialog: *"Revert Batch b-101? All 48 imported observations will be permanently purged."*
  - Upon confirmation, batch cascades deletion and updates status to `REVERTED`.

#### Automated Acceptance Criteria
```gherkin
Scenario: Reverting an accidental batch import within 24 hours
  Given an ingestion batch "b-101" was committed 2 hours ago
  When the Clinic Admin clicks "data-testid=batch-rollback-btn-b-101"
  And confirms the deletion dialog
  Then the batch status updates to "REVERTED"
  And all observations linked to "b-101" are deleted from the database
  And the patient timeline no longer displays data from batch "b-101"
```

---

### 2.5 Page: Duplicate Candidate Resolution Queue (`/duplicates`)

#### State Specifications
- **Empty State:**
  - Displays green shield illustration with text: *"No Duplicate Records Detected"*.
  - Subtext: *"The system continuously scans patient records using phonetic and phone-hash algorithms. Your patient registry is clean."*
- **Populated State (Pending Merge Candidates):**
  - Renders split side-by-side cards comparing Record A (Target) and Record B (Candidate):
    - Left Column: Record A (Name, Age, Masked Phone, 14 Lab Results, Last Visit: 12-Oct-2026).
    - Right Column: Record B (Name, Age, Masked Phone, 3 Lab Results, Last Visit: 04-Jan-2026).
  - Radio group allows doctor to select surviving Primary Record.
  - Action Buttons:
    1. `[Confirm Atomic Merge]`: Prompts password verification modal, then re-links all records to Primary.
    2. `[Mark as Distinct]`: Permanently suppresses duplicate warnings between Record A and B.

#### Automated Acceptance Criteria
```gherkin
Scenario: Authorizing an atomic merge of duplicate patients
  Given Clinician RMP is reviewing duplicate pair "pair-12"
  When the user selects Record A as primary and clicks "data-testid=merge-confirm-btn-pair-12"
  And enters valid clinician password in re-authentication modal
  Then Record B status transitions to "MERGED" with pointer to Record A
  And all observations from Record B are re-linked to Record A
  And the action is recorded in the immutable audit ledger
```
