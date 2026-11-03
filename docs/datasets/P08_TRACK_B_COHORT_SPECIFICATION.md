# MIND-DM: Track B Longitudinal Inpatient Cohort Specification (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-002`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Track:** Track B — Longitudinal Type 2 Diabetes & Inpatient Risk Intelligence  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Implements selections from [P07_TRACK_B_T2D_PROFILE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TRACK_B_T2D_PROFILE.md) and [P07_MISSINGNESS_ANALYSIS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_MISSINGNESS_ANALYSIS.md).

---

## 1. Executive Cohort Architecture & Scientific Scope

Track B investigates macro-scale longitudinal clinical trajectories, inpatient risk stratification, and acute hospital readmissions among patients with diabetes.

### 1.1 Critical Scientific Boundary: Inpatient vs Outpatient EHR
A vital finding established in P04–P07 is that the acquired dataset—the **UCI 130-US Hospitals Diabetes Database (1999–2008)**—is an **acute multi-center inpatient hospitalization cohort**, not a continuous outpatient primary care registry.

Consequently:
- **Feasible Tasks**: Acute 30-day all-cause hospital readmission prediction, inpatient medication titration dynamics, and length of stay stratification.
- **Infeasible / Blocked Tasks**: Continuous outpatient HbA1c deterioration, outpatient drug dispensing adherence, and 5-year incidence of microvascular complications (diabetic retinopathy, nephropathy, diabetic foot ulcers). These tasks are formally designated as **BLOCKED** pending acquisition of longitudinal primary care registries (such as SIDIAP).

```
Track B Cohort Architecture:
┌────────────────────────────────────────────────────────────────────────┐
│ TRACK B: LONGITUDINAL INPATIENT DIABETES INTELLIGENCE                  │
├────────────────────────────────────────────────────────────────────────┤
│ PRIMARY DATASET: UCI Diabetes 130-US Hospitals (FROZEN)                │
│ - Total Recorded Encounters: 101,766                                   │
│ - Unique Patient Population: 71,518                                    │
│ - Multi-hospital Setting: 130 US Medical Centers (1999–2008)           │
│ - Primary Endpoint: Acute 30-Day All-Cause Readmission (<30 vs >=30)   │
│ - Longitudinal Scope: Repeat Inpatient Encounters over 10 Years        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Participant & Encounter Eligibility Criteria

### 2.1 Formal Eligibility Rules

| Criterion Category | Criterion Specification | Rationale & Evidence Grounding |
|---|---|---|
| **Population Age** | Adult patients ($\ge 18$ years of age). | Restricts analysis to adult-onset Type 2 diabetes and adult inpatient acute care. |
| **Diabetes Identification** | Presence of ICD-9 code `250.xx` as primary, secondary, or tertiary diagnosis, OR active prescription of antidiabetic agents. | Guarantees encounters represent genuine diabetes care admissions rather than incidental billing artifacts. |
| **Length of Stay (LOS)** | $1 \le \text{LOS} \le 14\text{ days}$. | Excludes outpatient observation stays (<24h) and long-term custodial chronic care stays (>14d). Profiled range: 1–14 days. |
| **Laboratory Availability** | At least 1 laboratory procedure performed during encounter. | Ensures minimum diagnostic surveillance was conducted (empirical mean is 43.10 procedures). |
| **Documented Outcome** | Explicit readmission label (`<30`, `>30`, `NO`). | Ensures complete ground truth for outcome evaluation (100% available). |
| **Exclusion: Mortality / Hospice**| **EXCLUDE** all encounters where discharge disposition indicates in-hospital death or transfer to hospice (`discharge_disposition_id` $\in \{11, 13, 14, 19, 20, 21\}$). | **Biostatistical Mandate**: Readmission within 30 days is biologically impossible for patients who expired in-hospital or entered terminal hospice care. Retaining them creates immortal time bias and false negatives. |

### 2.2 Impact of Eligibility Criteria on Cohort Size

```
Total Acquired Encounters:               101,766 (100.0%)
Less In-Hospital Mortality / Hospice:     -2,274 (2.23%)
─────────────────────────────────────────────────────────
Final Eligible Analytical Cohort:         99,492 (97.77%)
  - Unique Eligible Patients:             69,984
  - Primary Target (<30d Readmissions):   11,314 (11.37%)
```

---

## 3. Lookback & Prediction Horizon Protocol

Longitudinal prediction in Track B is anchored to the hospital discharge event:

```
[--- Prior 12 Months Utilization ---] [--- Index Admission Stay (1-14d) ---] | Discharge -> [--- Prediction Horizon (30d) ---]
Past Inpatient/ED/Outpatient Visits    Inpatient Labs, Meds, Diagnoses       t0               Readmitted (<30d) vs Not (<30d)
```

### 3.1 Temporal Window Definitions
1. **Index Event ($t_0$)**: The exact moment of patient discharge from the index hospitalization.
2. **Inpatient Observation Window ($[t_0 - \text{LOS}, t_0]$)**:
   - Duration: 1 to 14 days.
   - Available Information: Complete record of admission type, length of stay, laboratory test counts, diagnostic procedures, discharge medications, ICD-9 primary/secondary/tertiary diagnoses, and whether diabetic medications were titrated (`change == 'Ch'`).
3. **Prior Historical Window ($[t_0 - 12\text{ months}, t_0 - \text{LOS}]$)**:
   - Available Information: Historical healthcare utilization counts:
     - `number_inpatient`: Number of acute hospitalizations in the 12 months preceding index admission.
     - `number_emergency`: Number of emergency room visits in preceding 12 months.
     - `number_outpatient`: Number of outpatient clinic visits in preceding 12 months.
4. **Prediction Horizon**: **30 calendar days post-discharge** ($[t_0, t_0 + 30\text{ days}]$).

---

## 4. Medication Dynamics & Variable Nuance

The dataset documents 23 specific antidiabetic pharmacotherapies across 4 status values:

$$\text{Status} \in \{\text{No},\ \text{Steady},\ \text{Up},\ \text{Down}\}$$

### Crucial Distinction in Medication Types
- **What the Data Captures**: Inpatient physician orders, inpatient drug administration, and active dosage modifications made during the hospital stay.
- **What the Data DOES NOT Capture**:
  - Outpatient pharmacy claims.
  - Medication dispensing dates.
  - Refill persistence.
  - Patient pill-bottle adherence (e.g. MEMS cap tracking).
- **Rule for Downstream Modeling**: Models must frame medication features as **inpatient regimen titration dynamics**, never as outpatient adherence or compliance scores.

---

## 5. Explicitly Blocked Outpatient Objectives

To maintain documentation integrity and avoid scientific overreach, the following objectives are declared **BLOCKED**:

### 5.1 Outpatient Continuous HbA1c Deterioration
- **Status**: **BLOCKED**
- **Rationale**: HbA1c was measured in only 16.72% of hospitalizations (17,018 encounters). Furthermore, the dataset contains zero post-discharge outpatient lab records. Continuous longitudinal HbA1c trajectories cannot be reconstructed.

### 5.2 5-Year Incidence of Chronic Microvascular Complications
- **Status**: **BLOCKED**
- **Rationale**: Long-term microvascular endpoints (diabetic retinopathy, nephropathy, neuropathy) and cardiovascular outcomes (MACE) require continuous longitudinal outpatient survival time-to-event registries. In UCI 130, complication codes are cross-sectional admission diagnoses, not incident future events.

---

## 6. Audit Trail & Configuration Linkage

- Machine-Readable Freeze Config: [`configs/datasets/track_b_experimental_freeze.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/track_b_experimental_freeze.yaml)
- Master Selection Matrix: [`docs/datasets/P08_DATASET_SELECTION_MATRIX.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_DATASET_SELECTION_MATRIX.md)
- Prediction Protocol: [`docs/datasets/P08_PREDICTION_WINDOW_PROTOCOL.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_PREDICTION_WINDOW_PROTOCOL.md)
- Unresolved Blockers: [`docs/datasets/P08_UNRESOLVED_DATA_BLOCKERS.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_UNRESOLVED_DATA_BLOCKERS.md)
