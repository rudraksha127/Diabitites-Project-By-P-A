# P13: Track B Inpatient EHR Quality & Consistency Architecture
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Clinical Informatics Specialist & Healthcare Data Architect*

---

## 1. Domain Separation: Track B vs Track A

Track B represents episodic inpatient hospitalizations and longitudinal Electronic Health Record (EHR) data from the UCI 130-US Hospitals dataset (101,766 encounters, 71,518 unique patients).

### Mandatory Domain Separation Rule
Continuous glucose monitoring (CGM) artefact detectors—such as PISA compression drop screening, high-frequency Hampel filtering, or sensor warm-up detection—**MUST NEVER be applied to inpatient EHR data**.

Hospital laboratory measurements represent venous plasma assays performed on automated clinical chemistry analyzers (e.g., Roche Cobas, Beckman Coulter AU, Yellow Springs Instruments). Their sources of error, measurement cadences, and clinical meanings are fundamentally different from wearable subcutaneous electrochemical sensors.

---

## 2. Track B Quality Verification Rules

Implemented in [`SignalQualityAssessor.assess_track_b_inpatient`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/quality_assessment.py):

| Rule | Evaluation Field | Valid Range | Anomaly Action | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **Admission Glucose Range** | `admission_glucose_mg_dl` | $[20.0, 1000.0]\text{ mg/dL}$ | Flagged as `CATEGORY_K_UNKNOWN_ANOMALY` | Values $<20$ or $>1000$ represent transcription error or decimal shift |
| **Length of Stay (LOS)** | `time_in_hospital_days` | $[1, 14]\text{ days}$ | Flagged as `REVIEW_RECOMMENDED` | Benchmark boundary for acute hospitalizations |
| **Lab Procedure Counts** | `num_lab_procedures` | $[1, 150]$ | Flagged as `REVIEW_RECOMMENDED` | Outlier test volume |
| **Medication Change Conflicts** | 23 Antidiabetic Medications | Mutually exclusive categorical states | Flagged as `DUPLICATE_CONFLICT` | A medication cannot be simultaneously 'Up' and 'Down' in the same chart |

---

## 3. Preserving True Inpatient Clinical Emergencies

In hospitalized patients with diabetes, extreme laboratory results are often authentic clinical emergencies rather than measurement errors:
- **Diabetic Ketoacidosis (DKA):** Blood glucose $350 - 800\text{ mg/dL}$ with metabolic acidosis.
- **Hyperosmolar Hyperglycemic State (HHS):** Blood glucose often exceeds $600 - 1000\text{ mg/dL}$.
- **Iatrogenic Severe Hypoglycemia:** Blood glucose $< 40\text{ mg/dL}$ secondary to aggressive intravenous insulin therapy.

**Safety Invariant:** The engine does not truncate, clip, or delete high or low inpatient laboratory glucose values. Extreme values are flagged as `REVIEW_RECOMMENDED` or `ACCEPTABLE_SIGNAL` with full provenance, maintaining clinical authenticity for downstream readmission risk models.
