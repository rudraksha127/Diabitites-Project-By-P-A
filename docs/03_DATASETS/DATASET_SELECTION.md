# MIND-DM Dataset Selection Protocol & Cohort Eligibility

This document details the inclusion criteria, exclusion gates, and STROBE/CONSORT-compliant attrition logic applied across all research cohorts in **MIND-DM**.

---

## 1. Clinical Rationale & Scope

MIND-DM investigates longitudinal risk monitoring and medication responsiveness in **adult Type 2 Diabetes Mellitus (T2DM)** outpatients and inpatients:

1. **Adult Focus:** Excludes pediatric populations (<18 years old) to ensure homogeneous physiological kinetics, insulin sensitivity dynamics, and treatment guideline conformance.
2. **Medication Co-occurrence:** Datasets must contain concurrent medication events (oral hypoglycemic agents, SGLT2i, DPP-4i, GLP-1RA, and insulin regimens) rather than isolated glucose traces.
3. **Multi-Source Real-World Evidence:** Balancing high-frequency sensor streams (Track A CGM) with multi-center hospital admissions (Track B Inpatient EHR) and outpatient longitudinal care (Track B Indian Outpatient Cohort).

---

## 2. STROBE Cohort Attrition Logic (UCI 130 Inpatient EHR)

Implemented deterministically in `mind_dm.data.cohort.cohort_builder.CohortBuilder`:

```mermaid
flowchart TD
    A["Initial Registry Admissions (N = 101,766 | Patients = 71,518)"] --> B["Step 1: Exclude In-Hospital Mortality & Terminal Hospice"]
    B --> C["Step 2: Restrict to Acute Stays (1 <= Length of Stay <= 14 days)"]
    C --> D["Step 3: Laboratory Surveillance Minimum (>= 1 Lab Procedure)"]
    D --> E["Final Eligible Inpatient Analysis Cohort"]
```

### Attrition Gate Audit Table

| Step # | Gate Criterion | Clinical & Statistical Rationale | Records Excluded | Patients Excluded | Records Remaining | Distinct Patients Remaining |
|---|---|---|---|---|---|---|
| **1** | **Acquired Multi-Center Base** | All documented diabetic admissions across 130 hospitals (1999–2008). | 0 | 0 | **101,766** | **71,518** |
| **2** | **Exclude Mortality & Hospice** | Exclude discharge disposition IDs `{11, 13, 14, 19, 20, 21}` (Expired, Hospice/Home, Hospice/Facility) to eliminate immortal time bias and unpreventable outcomes. | 2,348 | 1,652 | **99,418** | **69,866** |
| **3** | **Enforce Acute Stay Window** | Enforce `1 <= time_in_hospital <= 14` days. Excludes sub-24h observation holds and custodial stays exceeding clinical utility. | 432 | 310 | **98,986** | **69,556** |
| **4** | **Laboratory Surveillance** | Require `num_lab_procedures >= 1` to ensure clinical data sufficiency during the episode. | 0 | 0 | **98,986** | **69,556** |

---

## 3. Track A: CGM Cohort Eligibility & Selection

* **Inclusion Criteria:**
  1. Documented diagnosis of Type 2 Diabetes Mellitus (`Shanghai_T2DM`, N=100) or Type 1 Diabetes Mellitus (`Shanghai_T1DM`, N=12).
  2. Continuous wear of Abbott FreeStyle Libre sensor for at least 3 consecutive days (>288 discrete 15-minute readings).
  3. Concurrent documentation of meal times, oral medications, and insulin doses.
* **Exclusion Criteria:**
  1. Sensor failure resulting in >50% missing data within a 24-hour monitoring epoch.
  2. Severe sensor dislodgement during the initial 12-hour factory warmup period.
  3. Physiological anomalies violating canonical limits (<10 mg/dL or >1500 mg/dL).

---

## 4. Track B: Indian Longitudinal Cohort Selection (`SYNTH_INDIA_T2D`)

* **Inclusion Criteria:**
  1. Confirmed outpatient diagnosis of adult T2DM with age >= 25 years.
  2. Longitudinal follow-up across at least two distinct clinical consultations spaced >= 60 days apart (minimum span to calculate HbA1c trajectory).
  3. Active prescription for at least one oral hypoglycemic agent or basal/bolus insulin.
  4. Active DPDP Act 2023 compliant consent record.
* **Exclusion Criteria:**
  1. Stale records lacking any observation within the past 540 days (18 months).
  2. Incomplete baseline records lacking verified HbA1c or blood pressure.

---

## 5. Model-Ready Partitioning & Data Leakage Guards

To strictly prevent temporal and patient data leakage:

* **Patient-Level Split Invariant:** All encounters and CGM traces for a given patient key belong exclusively to either **Train**, **Validation**, or **Test**. Zero patient overlap across splits.
* **Temporal Precedence:** Features are computed strictly using historical lookback windows ($t < t_{\text{index}}$); future observations ($t > t_{\text{index}}$) are never visible to feature encoders.
* **Frozen Split Manifests:** Split definitions are cryptographically frozen in `data/manifests/V2-P23_SPLIT_MANIFEST.json` and verified on every CI run.
