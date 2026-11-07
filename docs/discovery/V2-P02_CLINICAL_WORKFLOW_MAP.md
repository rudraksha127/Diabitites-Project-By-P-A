# MIND-DM — Outpatient Diabetes Clinical Workflow Map

**Document Identifier:** `V2-P02-FLOW-01`  
**Clinical Setting:** Outpatient Diabetology & Endocrinology Follow-Up Consultations (India)  
**Target Condition:** Adult Type 2 Diabetes Mellitus (T2DM)  

---

## 1. Executive Summary & Clinical Setting Context

In Indian private practices and tertiary hospital outpatient departments, an endocrinologist or consultant diabetologist manages between **35 and 60 patients per 4-hour morning session**. This restricts the average consultation window to **6 to 10 minutes per patient**.

In this compressed window, clinicians must synthesize fragmented longitudinal data spanning years:
- Multiple episodic paper laboratory printouts from disparate diagnostic chains (e.g., Lal PathLabs, SRL, Metropolis, local neighborhood labs).
- Handwritten clinical notes from previous visits.
- Variable brand names for identical generic molecules (e.g., over 60 commercial brands of metformin + vildagliptin combinations in India).
- Patient verbal recall of actual drug intake, which frequently diverges from hospital prescription records.

---

## 2. Current State Workflow (Baseline / Pre-MIND-DM)

### 2.1 Current Process Description & Friction Breakdown

1. **Intake & Vitals (Minutes 0–1):** Patient arrives with physical polythene folder containing loose lab printouts, prescription slips, and glucometer slips. Nurse or receptionist measures BP and weight.
2. **Document Triage & Assembly (Minutes 1–3):** Clinician flips through physical papers or scrolls through unorganized PDF attachments on WhatsApp/EMR to find the latest and penultimate HbA1c, serum creatinine (eGFR), and urine ACR.
3. **Verbal Medication Interrogation (Minutes 3–5):** Clinician asks what medicines the patient is currently taking. Patient frequently responds with visual tablet descriptors ("the round white sugar tablet morning and night, and the small yellow heart tablet"). Clinician spends 2 minutes deducing generic equivalents, dosages, and compliance.
4. **Cognitive Synthesis & Therapy Plan (Minutes 5–8):** Clinician calculates whether glycemic control is deteriorating or improving, weighs kidney function status against drug contraindications (e.g., metformin/SGLT2i dose adjustment thresholds), and decides whether to escalate therapy. Due to lack of clear historical trendlines and time pressure, **clinical inertia** often occurs (postponing insulin or intensification to the "next visit").
5. **Prescription Writing (Minutes 8–10):** Clinician writes prescription (paper or EMR) and verbally instructs patient.

### 2.2 Current State Swimlane Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    actor Nurse as Nurse / Care Coordinator
    actor Doctor as Endocrinologist / Diabetologist
    actor EMR as Legacy EMR / Paper Folder

    Patient->>Nurse: Presents with physical paper folder & lab slips
    Nurse->>Nurse: Checks BP, weight, random capillary glucose
    Nurse->>Doctor: Hands physical chart & patient enters cabin
    Doctor->>EMR: Searches for previous visit notes (often incomplete)
    Doctor->>Patient: Asks for latest HbA1c & lab reports
    Patient->>Doctor: Hands over mixed loose lab papers from external labs
    Doctor->>Doctor: Flips through paper papers, mentally reconstructing trend
    Doctor->>Patient: "Which sugar tablets did you take yesterday?"
    Patient->>Doctor: "The oval blue one before breakfast..."
    Doctor->>Doctor: Mentally maps brand to generic dose; guesses adherence
    Doctor->>Doctor: High cognitive load; decides whether to intensify therapy
    Doctor->>Doctor: Writes prescription & lab order
    Doctor->>Patient: Explains dosage & schedule (rushed)
```

---

## 3. Future State Workflow (MIND-DM Longitudinal Intelligence)

### 3.1 Future State Process Description

1. **Pre-Consultation Longitudinal Synthesis (0 min clinician effort):** Prior to patient entry, MIND-DM ingests lab results and pharmacy refill/dispensing events, normalizes units (e.g., mg/dL vs mmol/L), harmonizes brand names to standardized RxNorm/generic classes, and updates the patient's continuous longitudinal timeline.
2. **Glanceable Pre-Consultation Summary (15–30 seconds):** Clinician opens MIND-DM dashboard:
   - Visual trajectory of HbA1c, eGFR, and systolic BP over the past 24 months.
   - **Medication Intelligence Ledger:** Displays prescribed regimens alongside dispensing gaps and calculated Proportion of Days Covered (PDC).
   - **Clinical Decision Support (CDS) Cards:** Flags clinically significant deterioration patterns with calibrated conformal prediction intervals (e.g., *"HbA1c projected to exceed 8.5% over next 90 days with 90% confidence under current regimen and adherence"*).
3. **Focused High-Value Clinical Conversation (Minutes 1–7):** Freed from paper hunting and brand guessing, clinician engages directly with patient on barriers to compliance, lifestyle modifications, and shared decision-making regarding therapy escalation.
4. **Informed Clinical Decision (Minutes 7–8):** Clinician confirms medication changes with clear historical safety context (e.g., verifying eGFR stability prior to SGLT2i addition). Clinician retains 100% diagnostic and prescribing authority.
5. **Care Plan Finalization (Minutes 8–9):** System generates visit summary with explicit provenance links back to source lab values and visit records.

### 3.2 Future State Swimlane Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    actor Platform as MIND-DM Engine
    actor Doctor as Endocrinologist / Diabetologist
    actor EHR as Clinic EMR / Portal

    Platform->>Platform: Ingests labs, dispenses, normalizes units & brands
    Platform->>Platform: Computes longitudinal trajectories & PDC adherence
    Platform->>Platform: Evaluates calibrated CDS deterioration risk (Shadow/Support)
    Patient->>Doctor: Enters consultation cabin
    Doctor->>Platform: Glances at Longitudinal Clinical Summary (<30 sec)
    Note over Doctor,Platform: Clinician sees: 2-yr HbA1c trend, eGFR stability, brand-to-generic ledger, PDC=64%
    Doctor->>Patient: Targeted discussion: "I notice you had difficulty getting the Gliptin refill last month..."
    Patient->>Doctor: Confirms adherence hurdle due to pharmacy stock
    Doctor->>Doctor: Confident evaluation of true physiological control vs adherence gap
    Doctor->>EHR: Finalizes calibrated therapeutic adjustment
    Doctor->>Platform: Clicks one-click provenance audit if verifying specific lab source
```

---

## 4. Quantitative Workflow Impact Comparison

| Metric | Current State (Baseline) | Future State (MIND-DM) | Projected Delta | Clinical Impact |
|:---|:---:|:---:|:---:|:---|
| **Pre-consultation chart review time** | 3.5 – 5.0 mins | 0.5 – 1.0 min | **-75%** | Reallocates ~3 minutes per patient to clinical dialogue |
| **Medication history reconciliation time** | 2.0 – 3.0 mins | 0.5 min | **-80%** | Visual ledger replaces verbal brand guessing |
| **Identification of non-adherence vs drug failure** | Unreliable verbal self-report | Objective PDC & refill continuity indicators | **High accuracy** | Prevents inappropriate drug escalation when non-adherence is the root cause |
| **Early detection of silent renal decline (eGFR drop)** | Frequently missed until late stage | Longitudinal rate-of-change alerts with trendlines | **Proactive** | Timely dose titration of renally cleared anti-diabetic agents |
| **Clinician documentation / cognitive fatigue** | High (mental arithmetic & paper search) | Low (consolidated graphical interface) | **Substantial reduction** | Mitigates burnout in high-volume Indian outpatient clinics |
