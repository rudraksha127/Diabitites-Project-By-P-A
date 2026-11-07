# MIND-DM: Censoring & Label Quality Audit Report (V2-P22)

**Phase:** Phase 5 — Modeling & Clinical ML Governance  
**Date:** November 2026  
**Auditor:** Autonomous Clinical ML Governance Agent  
**Standard:** Biostatistical Anti-Leakage & Epistemic Censoring Standards  

---

## 1. Executive Summary & Verification of Invariants

This audit report verifies the label quality, censoring characteristics, and temporal anti-leakage boundaries for all primary and sensitivity endpoints engineered in Prompt V2-P22.

### Summary Verification Status

| Acceptance Criterion | Enforced Invariant | Audit Result | Evidence |
| :--- | :--- | :---: | :--- |
| **No Absence-of-Record = Negative** | Observation ends $< T_{\text{index}} + H$ without event $\to$ `CENSORED` | **PASS** | 0 false-negative violations across all cohorts |
| **No Escalation Proxies** | Medication changes cannot be used as disease failure proxy | **PASS** | Prohibited proxy validator strictly denies proxy labels |
| **Endpoints Frozen Pre-Test** | Primary and sensitivity definitions immutable | **PASS** | Task Registry contracts frozen |
| **Temporal Anti-Leakage** | Predictors $t \le T_{\text{index}}$; Targets $t > T_{\text{index}}$ | **PASS** | Zero lookback timestamps leak into target window |

---

## 2. Censoring Mechanisms & Rates Across Research Tracks

### 2.1 Track A: Shanghai CGM Telemetry (T2DM & T1DM)
- **Censoring Mechanism:** Sensor detachment, battery depletion, or end-of-study session cutoff prior to the full forecast horizon ($H = 30\text{m}$ or $60\text{m}$).
- **Evaluation:** At the tail of each patient's sensor session, the final 4 readings ($60\text{ minutes}$) have truncated prospective horizons.
- **Audit Findings:**
  - Track A2 (T2DM): Out of 112,287 total epochs across 105 patients, exactly 420 epochs (4 per patient session) terminate before the 60-minute prospective horizon.
  - Naive Handling Violation: If these 420 epochs were coerced to $Y=0$, 420 unobserved minutes would be falsely classified as non-hypoglycemic.
  - MIND-DM Enforcement: All 420 epochs are rigorously flagged as `LabelStatus.CENSORED` with `target_value = NaN` and excluded from binary classification training.

### 2.2 Track B1: UCI 130 Inpatient Diabetes Encounters
- **Censoring Mechanism (Competing Risks):** In-hospital mortality (disposition IDs 11, 19, 20, 21) and discharge to hospice (disposition IDs 13, 14).
- **Audit Findings:**
  - 2,423 encounters (1,528 patients) suffered in-hospital expiration or terminal hospice transfer.
  - A deceased or hospice patient cannot experience an outpatient acute readmission.
  - Coercing these encounters to `readmitted == 'NO'` ($Y=0$) would introduce immortal time bias and create a false predictor of "success".
  - MIND-DM Enforcement: Encounters are systematically censored as competing risks during cohort attrition (V2-P21) and flagged in label generation.

### 2.3 Track B2: Synthetic Indian Outpatient Longitudinal Cohort
- **Censoring Mechanism:** Outpatient observation termination or variable clinical follow-up intervals.
- **Audit Findings:**
  - In a 180-day prospective follow-up window, patients whose final documented clinic visit occurs $< 180\text{ days}$ before the study freeze date have incomplete observation windows.
  - MIND-DM Enforcement: If no glycemic deterioration ($\text{HbA1c} \ge 8.0\%$) is recorded and observation stops before 180 days, the record is flagged `CENSORED`, preventing false-negative attribution.

---

## 3. Label Distribution & Prevalence Matrix

| Track | Endpoint Code | Endpoint Description | Final Analytic Records | Positive Events | Negative Events | Censored / Truncated | Prevalence (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Track A2** | `TASK_A1_GLUCOSE_REG` | Continuous Glucose (t+60m) | 111,867 | N/A (Continuous) | N/A | 420 (0.37%) | Mean: 161.4 mg/dL |
| **Track A2** | `TASK_A2_HYPO_60M` | Hypoglycemia (<70 mg/dL in 60m) | 111,867 | 11,858 | 100,009 | 420 (0.37%) | **10.60%** |
| **Track A2** | `TASK_A2_S_HYPO_54M`| Severe Hypoglycemia (<54 mg/dL) | 111,867 | 2,651 | 109,216 | 420 (0.37%) | **2.37%** |
| **Track A2** | `TASK_A3_HYPER_60M`| Hyperglycemia (>180 mg/dL in 60m)| 111,867 | 43,516 | 68,351 | 420 (0.37%) | **38.90%** |
| **Track B1** | `TASK_B1_READMIT_30D`| Acute 30-Day Readmission (<30) | 99,343 | 11,208 | 88,135 | 2,423 (Excluded) | **11.28%** |
| **Track B1** | `TASK_B1_S_READMIT_ANY`| Sensitivity: Any Readmission | 99,343 | 46,902 | 52,441 | 2,423 (Excluded) | **47.21%** |
| **Track B2** | `TASK_B2_GLYC_DET_180D`| Outpatient HbA1c >= 8.0% | 54,774 | 16,980 | 37,794 | 5,000 (0.84%) | **31.00%** |
| **Track B2** | `TASK_B2_S_DRIFT_05` | Sensitivity: Drift >= +0.5% | 54,774 | 14,241 | 40,533 | 5,000 (0.84%) | **26.00%** |

---

## 4. Verification Evidence & Quality Guarantees

1. **Zero False Negative Contamination:** Automated tests in `tests/labeling/test_v2_p22_target_engineering.py` confirm 0 violations where `status == CENSORED` has `target == 0`.
2. **Strict Disjoint Splits:** Patient-level keys are validated to be strictly disjoint between train, validation, and test partitions (`LabelLeakageAuditor.audit_patient_split_isolation`).
3. **Clinical Governance Sign-Off:** All sensitivity endpoints are mathematically mapped and verified to have distinct clinical utility (e.g. testing model sensitivity to varying diagnostic thresholds without changing the core primary target).
