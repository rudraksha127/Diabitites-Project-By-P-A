# MIND-DM — Usability Task Evaluation & Benchmark Protocol

**Document Identifier:** `V2-P08-USA-01`  
**Version:** 1.0 (Synthetic Task Benchmark Protocol)  
**Status:** **UNVALIDATED CLINICAL PROTOTYPE — PENDING HUMAN FIELD VALIDATION**  
**Compliance Invariant:** Decisions D-003 & D-004 (Zero Fabricated Clinical Interviews or User Tests)  

---

## 1. Statutory Notice & Field Validation Status

> ### [!IMPORTANT] MANDATORY INTEGRITY STATEMENT
> In accordance with MIND-DM Governance Invariant D-003 and D-004, **no live clinician usability tests or empirical user trial data have been fabricated**.
> 
> The tasks, metrics, and cognitive evaluation rubrics defined in this document represent a **reproducible usability testing protocol** designed for prospective evaluation once pilot clinical agreements (D-016) are operational. All benchmark timings represent engineering design targets rather than empirical field observations.

---

## 2. Standardized Clinical Usability Tasks

### Task 1: 30-Second Pre-Consultation Glycemic & Renal Status Scan
- **Clinical Scenario:** Patient enters consultation cabin; clinician opens patient workspace.
- **Task Objective:** Determine: (1) Latest HbA1c value, (2) HbA1c trajectory direction over past 24 months, and (3) Current CKD renal stage.
- **Target Time-to-Completion:** **$\le 15\text{ seconds}$** (Design Benchmark).
- **Target Success Rate:** $100\%$ on first attempt.
- **Critical Failure Criterion:** Clinician fails to notice an eGFR $<60\text{ mL/min/1.73m}^2$ or misreads HbA1c units.
- **UI Mechanism Evaluated:** `<GlanceMetricCard />` and 30-second summary header (`CTL-SUM-001` to `CTL-SUM-004`).

---

### Task 2: Detecting Medication Refill Gaps vs True Therapy Failure
- **Clinical Scenario:** Patient's HbA1c has risen from $7.6\%$ to $8.8\%$ over 6 months despite unchanged prescription.
- **Task Objective:** Determine whether the glycemic elevation is concurrent with a pharmacy dispensing gap (PDC $<80\%$) or indicates secondary oral agent failure under full adherence.
- **Target Time-to-Completion:** **$\le 25\text{ seconds}$**.
- **Critical Failure Criterion:** Clinician escalates medication dosage believing patient was fully adherent, missing a 42-day refill gap.
- **UI Mechanism Evaluated:** 5-tier medication timeline track with dashed refill gap hatching and PDC badge.

---

### Task 3: Tracing Laboratory Result Provenance
- **Clinical Scenario:** An isolated Fasting Blood Glucose of $310\text{ mg/dL}$ appears on the timeline between two normal readings.
- **Task Objective:** Clinician must inspect the underlying source document to verify reporting laboratory, collection date, and certifying pathologist.
- **Target Time-to-Completion:** **$\le 10\text{ seconds}$** (single click).
- **Critical Failure Criterion:** Clinician cannot find the source lab or must navigate away from the consultation workspace.
- **UI Mechanism Evaluated:** Click-to-provenance popover modal (`CTL-CAN-004`).

---

### Task 4: Evaluating Conformal CDS Trajectory Warning & Clinician Override
- **Clinical Scenario:** Assistive CDS flags a 90-day projected deterioration risk ($90\%$ CI: $[8.6\%, 9.3\%]$).
- **Task Objective:** Review the conformal warning, inspect contributing risk factors (refill gap), and record an acknowledgment or clinical override.
- **Target Time-to-Completion:** **$\le 20\text{ seconds}$**.
- **Critical Failure Criterion:** Clinician feels pressured to adopt an automated recommendation; system fails to display non-device statutory disclaimer.
- **UI Mechanism Evaluated:** Conformal warning card (`CTL-CDS-001` to `CTL-CDS-004`).

---

### Task 5: Documenting and Finalizing Outpatient Consultation Note
- **Clinical Scenario:** Clinician completes discussion with patient; records impression, adjusted therapy plan, and orders quarterly follow-up.
- **Task Objective:** Open documentation drawer, enter clinical impression, and cryptographically sign encounter.
- **Target Time-to-Completion:** **$\le 45\text{ seconds}$**.
- **Critical Failure Criterion:** Data loss upon accidental tab switch or browser refresh.
- **UI Mechanism Evaluated:** Consultation Documentation Drawer and Encounter Sign action (`CTL-CLN-002`).

---

## 3. Usability Evaluation Metrics & Rubric

When prospective human field evaluation commences, each session will be scored against the standard System Usability Scale (SUS) and clinical NASA-TLX cognitive workload indices:

| Usability Metric | Target Design Threshold | Clinical Safety Implication |
|:---|:---:|:---|
| **System Usability Scale (SUS)** | $\ge 85 / 100$ (Grade A) | High adoption, minimal training required |
| **NASA-TLX Mental Demand** | $\le 25 / 100$ | Prevents cognitive overload during 4-hour clinic sessions |
| **Glanceability Latency (Task 1)** | $\le 15\text{ seconds}$ | Preserves time for physician-patient communication |
| **Diagnostic Reversal Rate** | $0\%$ error tolerance | Zero misinterpretations of units, dates, or lab values |
| **Provenance Inspection Latency** | $\le 5\text{ seconds}$ | Immediate trust verification for disputed findings |
