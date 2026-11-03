# MIND-DM — Prompt 15: Class Imbalance, Label Prevalence & Sample Sufficiency Report

## 1. Executive Summary & Policy on Synthetic Resampling

Real-world clinical diabetes data exhibits severe, natural class imbalance. Acute hypoglycemia events in well-managed outpatients occur in $< 3\%$ of observation windows, whereas postprandial hyperglycemia occurs in $35–50\%$.

### Strict Ground-Truth Invariant:
> **Synthetic oversampling algorithms (e.g. SMOTE, ADASYN, GANs) must NEVER be used to generate, augment, or alter ground-truth prediction labels.**

Ground truth reflects empirical patient biology. Artificially inflating positive counts corrupts prospective prevalence, invalidates epidemiological baselines, and destroys calibration. Resampling (if explored during model experimentation in Prompt 16+) must be confined strictly to training-split optimization and never applied to test sets or ground-truth label tables.

---

## 2. Comprehensive Empirical Prevalence Ledger

Recorded directly from the model-ready label artifacts in [`data/model_ready/labels_manifest.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/labels_manifest.json):

### 2.1 Track A: Shanghai T1DM Ambulatory Cohort
| Split | Windows ($N$) | Unique Patients | Hypoglycemia 60m Positives | Hypo Prevalence (%) | Hyperglycemia 60m Positives | Hyper Prevalence (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 200 | 8 | 13 | **6.50%** | 87 | **43.50%** |
| **Validation** | 50 | 2 | 0 | **0.00%** | 26 | **52.00%** |
| **Test** | 50 | 2 | 6 | **12.00%** | 18 | **36.00%** |
| **Total** | 300 | 12 | 19 | **6.33%** | 131 | **43.67%** |

*Biostatistical Note on T1DM Validation Split*: In the small 12-patient T1DM cohort, the two patients assigned to validation happened to maintain tight glycemic control without observed hypoglycemia during the 50 extracted evaluation windows. This natural variation reinforces why patient-clustered bootstrapping and pooling across T1DM/T2DM are necessary for robust statistical testing.

### 2.2 Track A: Shanghai T2DM Ambulatory Cohort
| Split | Windows ($N$) | Unique Patients | Hypoglycemia 60m Positives | Hypo Prevalence (%) | Hyperglycemia 60m Positives | Hyper Prevalence (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 700 | 70 | 11 | **1.57%** | 266 | **38.00%** |
| **Validation** | 150 | 15 | 17 | **11.33%** | 24 | **16.00%** |
| **Test** | 150 | 15 | 4 | **2.67%** | 62 | **41.33%** |
| **Total** | 1,000 | 100 | 32 | **3.20%** | 352 | **35.20%** |

### 2.3 Track B: UCI 130 Inpatient Hospitalization Cohort
| Split | Encounters ($N$) | Unique Patients | 30-Day Readmission Positives | Readmission Prevalence (%) | Severe Inpatient Glycemia Positives | Glycemia Prevalence (%) | Censored Encounters |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 1,424 | 1,240 | 142 | **10.14%** | 134 | **9.41%** | 23 (1.61%) |
| **Validation** | 302 | 280 | 32 | **10.60%** | 29 | **9.60%** | 5 (1.65%) |
| **Test** | 274 | 262 | 28 | **10.22%** | 26 | **9.49%** | 4 (1.46%) |
| **Total** | 2,000 | 1,782 | 202 | **10.22%** | 189 | **9.45%** | 32 (1.60%) |

---

## 3. Modeling Feasibility Assessment by Task

| Task | Target Paradigm | Observed Event Count | Modeling Feasibility Verdict | Recommended Primary Metrics |
| :--- | :--- | :--- | :--- | :--- |
| **Task A1** | Continuous Regression | 1,300 Windows | **Fully Supported** | RMSE, MAE, Clarke Error Grid |
| **Task A2** | Sequence Forecasting | 1,300 Windows | **Fully Supported** | Vector RMSE, DTW |
| **Task A3** | Hypoglycemia Event | 51 Events (T1D + T2D) | **Supported (Imbalanced)** | AUPRC, Sensitivity @ 90% Specificity |
| **Task A4** | Hyperglycemia Event | 483 Events (T1D + T2D) | **Fully Supported (Balanced)** | AUROC, AUPRC, Brier Score |
| **Task A5** | Multi-Output Summary | 1,300 Windows | **Fully Supported** | Multi-Output RMSE, $R^2$ |
| **Task B3** | Inpatient Glycemic Crisis | 189 Encounters | **Fully Supported** | AUROC, AUPRC, Calibration |
| **Task B4** | 30-Day Readmission | 202 Encounters | **Fully Supported** | AUROC, AUPRC, $\Delta$ AUROC |
