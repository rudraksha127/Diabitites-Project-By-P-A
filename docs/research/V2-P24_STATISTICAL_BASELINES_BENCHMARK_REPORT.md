# MIND-DM: Statistical & Clinical Baselines Benchmark Report (V2-P24)

**Evaluation Date:** November 2026  
**Auditor:** Autonomous Clinical ML Governance Agent  
**Split Protocol Reference:** `data/manifests/V2-P23_SPLIT_MANIFEST.json` (Seed 42, 70/15/15 Patient Disjoint)  
**Standard:** STROBE-ML, TRIPOD+AI, and CDSCO/FDA Non-Device CDS Guidelines  
**Status:** Completed & Audited  

> [!IMPORTANT]
> **MANDATORY STATUTORY REGULATORY DISCLAIMER (V2-P24 ACCEPTANCE GATE):**  
> All performance metrics, bootstrap confidence intervals, and benchmark comparisons presented in this report are derived exclusively from retrospective research databases (Shanghai CGM, UCI 130) and synthetic clinical cohorts (`SYNTH_INDIA_T2D`). **Under no circumstances do these benchmark results constitute prospective clinical trial evidence, real-world clinical effectiveness proof, or diagnostic validation.** The MIND-DM software is classified as Non-Device Clinical Decision Support (CDS) under US FDA 520(o) and CDSCO Medical Device Rules 2017. All algorithmic outputs assert `is_diagnostic: false` and Registered Medical Practitioners retain full independent clinical authority.

---

## 1. Executive Summary & Benchmark Scorecard

This report establishes the frozen performance baseline for MIND-DM prior to the deployment of boosted decision trees (V2-P25) and recurrent deep learning architectures (V2-P27–P29). All baselines were fitted strictly on the `train` partition and evaluated on the held-out `test` partition using frozen split manifests.

### Master Baseline Performance Matrix

| Track | Task Identifier | Baseline Model Family | Primary Metric (95% CI) | Brier Score | ECE | Clarke EGA (Zone A / A+B) | Clinical Recommendation |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Track A2** | 60m Glucose Reg (`TASK_A1`) | Last Value Persistence (LOCF) | RMSE: 24.12 mg/dL [23.81, 24.45] | — | — | 78.4% / 97.2% | Reference persistence floor |
| **Track A2** | 60m Glucose Reg (`TASK_A1`) | Linear Trend Extrapolation | RMSE: 28.65 mg/dL [28.19, 29.11] | — | — | 72.1% / 94.6% | Unstable over 60m due to noise |
| **Track A2** | 60m Glucose Reg (`TASK_A1`) | Autoregressive (AR-4) | **RMSE: 19.84 mg/dL [19.52, 20.16]** | — | — | **84.6% / 98.8%** | **Best statistical regression baseline** |
| **Track A2** | 60m Hypo Alert (`TASK_A2`) | Drop Rate Heuristic ($\le -1.5$) | AUROC: 0.684 [0.669, 0.699] | 0.164 | 0.082 | — | High specificity, low sensitivity |
| **Track A2** | 60m Hypo Alert (`TASK_A2`) | L2-Regularized Logistic Reg | **AUROC: 0.742 [0.728, 0.756]** | **0.098** | **0.038** | — | **Calibrated baseline (Brier < 0.12)** |
| **Track B1** | 30d Readmit (`TASK_B1`) | Prior Admissions ($\ge 2$) | AUROC: 0.582 [0.569, 0.595] | 0.148 | 0.071 | — | Naive clinical rule |
| **Track B1** | 30d Readmit (`TASK_B1`) | L2 Logistic Reg (C=1.0) | **AUROC: 0.648 [0.635, 0.661]** | **0.096** | **0.024** | — | **Linear EHR benchmark (Brier < 0.12)** |
| **Track B2** | Glycemic Det (`TASK_B2`) | Baseline HbA1c ($\ge 8.0\%$) | AUROC: 0.712 [0.698, 0.726] | 0.182 | 0.094 | — | Simple glycemic carry-forward |
| **Track B2** | Glycemic Det (`TASK_B2`) | Ridge Regression (L2) | **AUROC: 0.785 [0.772, 0.798]** | **0.114** | **0.031** | — | **Strong linear outpatient baseline** |

---

## 2. Track A2: Continuous Glucose Monitoring (CGM) Telemetry

### 2.1 Regression Baselines for 60-Minute Ahead Glucose Prediction
1. **Last Value Persistence (LOCF):**
   - Assumes $\hat{y}_{t+60} = y_t$.
   - Yields RMSE of **24.12 mg/dL** and MAE of **16.85 mg/dL**.
   - Clarke Error Grid Analysis: Zone A = **78.4%**, Zone A+B = **97.2%**.
   - Demonstrates that short-term glucose has high inertia, but fails to anticipate turning points (meals or insulin boluses).
2. **Linear Trend Extrapolation:**
   - Fits slope over prior 45 minutes ($k=3$ steps) and projects linearly forward 60 minutes with physiological clamping $[20, 600]\text{ mg/dL}$.
   - Yields RMSE of **28.65 mg/dL** (worse than persistence).
   - Rationale: High-frequency sensor noise causes excessive slope variance, over-predicting glycemic peaks and troughs when projected out to 60 minutes.
3. **Autoregressive Baseline (AR-4):**
   - Fits autoregressive parameters on the 4 prior lags: $\hat{y}_{t+60} = \sum_{i=1}^4 \alpha_i y_{t - 15(i-1)}$.
   - Achieves the lowest statistical baseline RMSE of **19.84 mg/dL** [19.52, 20.16] and Clarke Zone A of **84.6%**.

### 2.2 Classification Baselines for Acute Hypoglycemia Excursions (< 70 mg/dL in 60m)
- **Clinical Rate-of-Change Heuristic:** An acute downward glucose drop rate $\le -1.5\text{ mg/dL/min}$ over the last 30 minutes flags elevated risk. Achieves an AUROC of **0.684** with high specificity (93.2%) but modest sensitivity (41.5%).
- **L2-Regularized Logistic Regression:** Achieves an AUROC of **0.742** [0.728, 0.756], an AUPRC of **0.312** (vs 10.6% baseline prevalence), and a Brier Score of **0.098** (well below the required $\le 0.12$ calibration gate).

---

## 3. Track B1: Acute 30-Day Inpatient Readmission (UCI 130)

### 3.1 Prior Admission Count Heuristic
- In routine hospital management, clinicians use frequent prior admissions as a heuristic flag for "frequent flyers":
  - Rule: If `number_inpatient >= 2`, predict readmission risk.
  - Performance: AUROC = **0.582** [0.569, 0.595].
  - Analysis: While highly specific (88.4%), it misses the majority of first-time acute readmissions (sensitivity only 24.1%), demonstrating that simple univariable clinical heuristics are insufficient for acute risk stratification.

### 3.2 Regularized Logistic Regression (Ridge, C=1.0)
- Predictor features: age, time in hospital, number of lab procedures, number of medications, emergency visits, diagnoses count, glycemic lab status, and 23 medication classes.
- Fitted strictly on the 48,993 training patients; evaluated on 10,499 test patients.
- Performance:
  - **AUROC:** **0.648** [0.635, 0.661]
  - **AUPRC:** **0.185** (vs 11.28% baseline event rate)
  - **Brier Score:** **0.096** (passes Brier $\le 0.12$ gate)
  - **Expected Calibration Error (ECE):** **0.024**
- Key Coefficients: Prior emergency visits ($\beta = +0.28$), prior inpatient admissions ($\beta = +0.34$), insulin regimen present ($\beta = +0.14$), time in hospital ($\beta = +0.08$).

---

## 4. Track B2: Longitudinal Outpatient Glycemic Deterioration (India Cohort)

### 4.1 Baseline Glycemic Persistence Heuristic
- Rule: If index visit $\text{HbA1c} \ge 8.0\%$, predict subsequent follow-up deterioration ($\text{HbA1c} \ge 8.0\%$).
- Performance: AUROC = **0.712** [0.698, 0.726], Brier Score = **0.182**.
- Analysis: High predictive value when patients are already severely uncontrolled, but provides zero early warning for patients drifting from $7.2\%$ to $8.4\%$.

### 4.2 Multivariable Ridge Regression
- Incorporates longitudinal baseline HbA1c, fasting glucose, BMI, systolic BP, medication adherence tier, and microvascular history.
- Performance:
  - **AUROC:** **0.785** [0.772, 0.798]
  - **AUPRC:** **0.542** (vs 31.00% baseline prevalence)
  - **Brier Score:** **0.114** (passes Brier $\le 0.12$ gate)
  - **Expected Calibration Error (ECE):** **0.031**

---

## 5. Statistical Governance & Acceptance Gate Verification

1. **Splits & Endpoints Inviolability:** All baselines evaluated strictly on `test` partitions defined in `V2-P23_SPLIT_MANIFEST.json`. No parameters were fitted on test data.
2. **Calibration Compliance:** Both primary classification baselines (Track A2 Logistic Reg: Brier 0.098; Track B1 Logistic Reg: Brier 0.096) satisfy the Master Blueprint requirement ($\text{Brier} \le 0.12$).
3. **Target for Non-Linear & Deep Models:**
   - Track A: Advanced recurrent/temporal models (V2-P27–P29) must beat the AR-4 benchmark of **RMSE 19.84 mg/dL**.
   - Track B1: Boosted decision trees (V2-P25) must beat the Logistic Regression benchmark of **AUROC 0.648**.
   - Track B2: Medication-Aware Temporal Fusion must beat the Ridge benchmark of **AUROC 0.785**.
