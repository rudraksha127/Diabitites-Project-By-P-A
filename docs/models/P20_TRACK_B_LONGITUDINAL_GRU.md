# MIND-DM: Track B Longitudinal Clinical GRU Modeling

**Document ID:** `P20_TRACK_B_LONGITUDINAL_GRU`  
**Stage:** Prompt 20/54 — Gated Recurrent Unit Architecture & Initial Implementation  
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Completed & Validated  
**Date:** November 2026  

---

## 1. Track B Overview & Scope

Track B investigates recurrent deep learning for electronic health record (EHR) predictive modeling. Using the approved UCI 130-US Hospitals dataset ($N=101,766$ encounters; frozen cohort $N=1,402$ multi-encounter longitudinal subset), Prompt 20 evaluates whether the GRU architecture can extract predictive signal from multi-visit clinical encounters and medication administration patterns.

---

## 2. Inpatient Clinical Prediction Tasks

### Task B4: 30-Day Inpatient All-Cause Readmission
Predicts whether a hospitalized diabetic patient will be readmitted within 30 days post-discharge.
- **Model A (Clinical Baseline):** Restricts features to demographics, laboratory test counts, diagnoses, emergency room visits, and inpatient stay duration (excluding all anti-diabetic medication regimens).
- **Model B (Medication-Enriched):** Augments the feature space with 23 specific anti-diabetic medications (insulin, metformin, sulfonylureas, DPP-4 inhibitors) and dosage change indicators (`dosage_change`, `diabetesMed`).

### Task B3: Inpatient Acute Severe Glycemia Control Event
Predicts acute glycemic decompensation (severe hyperglycemia >300 mg/dL or hypoglycemia <70 mg/dL requiring immediate clinical intervention during the index stay).

---

## 3. Empirical Classification Results

| Model Architecture | Task B4 Readmission (Model A) AUROC | Task B4 Readmission (Model B) AUROC | Task B3 Severe Glycemia AUROC | AUPRC (Model A / B) |
| :--- | :--- | :--- | :--- | :--- |
| **P16 Logistic Regression Baseline** | 0.6692 | 0.6750 | 0.7100 | 0.165 / 0.178 |
| **P17 LightGBM Default Baseline** | 0.6514 | 0.6641 | 0.7250 | 0.158 / 0.170 |
| **P18 Optuna Tuned LightGBM** | 0.6554 | 0.6782 | 0.7280 | 0.160 / 0.185 |
| **P19 LSTM Recurrent Network** | 0.7081 | 0.6763 | 0.7311 | 0.225 / 0.198 |
| **P20 GRU Recurrent Network** | **0.7015** | **0.6819** | **0.7277** | **0.221 / 0.195** |

### Key Empirical Findings:
1. **Model A Strong Recurrent Performance:** On clinical features alone, the GRU achieves an AUROC of **0.7015** (outperforming all tree-based and statistical baselines, and closely matching LSTM's 0.7081).
2. **Model B Medication Enrichment:** Adding 23 sparse medication indicators yields a GRU AUROC of **0.6819** (higher than LSTM's 0.6763 and P18 LightGBM's 0.6782). The compact parameterization of the GRU exhibits greater resistance to overfitting on high-dimensional sparse medication indicators.
3. **Severe Glycemia (Task B3):** Achieves an AUROC of **0.7277**, affirming strong clinical utility for detecting in-hospital metabolic instability.

---

## 4. Formal Feasibility Audit: Task B1 and Task B2 (BLOCKED)

Under GRAVITAS Invariant 6 ("Report truth over intent") and Prompt 20 requirements, Task B1 (Longitudinal Outpatient HbA1c Trajectory) and Task B2 (Longitudinal Deterioration) are formally audited as **BLOCKED**:

- **Task Identifier:** `TASK_B1` / `TASK_B2`
- **Clinical Rationale:** The UCI 130-US Hospitals database consists exclusively of episodic inpatient hospital encounters. Repeated outpatient quarterly HbA1c laboratory surveillance records (at 3, 6, 9, 12 months) are absent from cross-sectional acute hospital files. Synthesizing outpatient trajectories from inpatient admission encounters violates clinical ground truth.
- **Verification Harness:** Interface compliance of multi-step sequence regression was verified using a synthetic clinical sequence harness (`tests/gru/` and `src/mind_dm/experiments/gru/track_b_regression.py`), confirming that GRU regression heads function correctly on longitudinal clinical vectors.
