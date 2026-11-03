# MIND-DM: Data Splitting Policy & Anti-Leakage Protocol
## Document ID: `P03_DATA_SPLITTING_POLICY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Specification  
**Foundation References:** [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md)  
**Companion Documents:** [P03_EXPERIMENT_CONFIGURATION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_CONFIGURATION.md) | [P03_REPRODUCIBILITY_PROTOCOL.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_REPRODUCIBILITY_PROTOCOL.md) | [P03_DATASET_PROVENANCE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATASET_PROVENANCE.md) | [P03_EXPERIMENT_TRACKING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_TRACKING.md) | [P03_MODEL_VERSIONING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_MODEL_VERSIONING.md)

---

## 1. The Six Mandatory Splitting Rules

In healthcare machine learning, subtle data leakage produces artificially inflated benchmark scores that collapse upon prospective clinical deployment. MIND-DM strictly enforces six mandatory splitting rules across all experiments:

```
+----------------------------------------------------------------------------------------------------+
|                                  SIX MANDATORY DATA SPLITTING RULES                                |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  RULE 1: STRICT PATIENT-LEVEL INDEPENDENCE                                                         |
|  All observations belonging to a given pseudonym_id must reside exclusively in ONE partition:      |
|  either Train, Validation, or Test. Cross-partition patient leakage is an automatic FAIL.         |
|                                                                                                    |
|  RULE 2: STRICT TEMPORAL CAUSALITY (NO LOOKAHEAD)                                                 |
|  Historical feature windows must end strictly at t0. No future observations (t > t0) may be used  |
|  for rolling averages, interpolation, or trend indicators.                                        |
|                                                                                                    |
|  RULE 3: TRAINING-ISOLATED PREPROCESSING FITTING                                                  |
|  Imputation statistics (medians/means) and feature scalers (RobustScaler, StandardScaler) must   |
|  be fit exclusively on the Training fold. Transforming Val/Test using whole-dataset stats is LEAK. |
|                                                                                                    |
|  RULE 4: TEST SET ISOLATION FROM HYPERPARAMETER TUNING                                            |
|  Test partition outcomes may never be consulted to select learning rates, architectures,         |
|  stopping epochs, or feature subsets. Test evaluation is strictly one-shot.                       |
|                                                                                                    |
|  RULE 5: THREE-WAY SPLIT FOR CALIBRATION (TRAIN / CALIBRATION / TEST)                             |
|  Post-hoc calibration parameters (temperature scaling, conformal non-conformity quantiles)        |
|  must be fit on an independent calibration fold, NOT on the test partition.                       |
|                                                                                                    |
|  RULE 6: TASK-SPECIFIC DOCUMENTED SPLIT POLICIES                                                  |
|  Splitting strategies must be explicitly tailored to the clinical question (e.g., patient-level   |
|  grouped splits for Track A; site-level or landmark-time splits for Track B).                     |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Track A Splitting Policy (CGM Time-Series)

In Track A (high-frequency continuous glucose monitoring), patient-specific baselines (insulin sensitivity, diurnal patterns, basal rate) vary widely across individuals. 

### 2.1 Primary Policy: Patient-Grouped Stratified Holdout
- **Partition Ratio:** $70\%$ Train, $15\%$ Validation (used for early stopping & calibration), $15\%$ Test.
- **Grouping Key:** `pseudonym_id`.
- **Stratification:** Stratified by patient-level glycemic variability (low vs. high coefficient of variation) and mean glucose, ensuring balanced clinical complexity across partitions.
- **Within-Patient Chronology:** Within each patient in the training set, data is processed in true chronological order to simulate real-world streaming.

### 2.2 Prohibited Anti-Patterns in Track A
- **Random Sample Splitting:** Randomly splitting 5-minute CGM points into train and test sets. *Consequence:* Adjacent points ($t$ and $t+5\text{ min}$) share $>95\%$ autocorrelation, resulting in massive memorization and fraudulent $\ge 99\%$ accuracy.
- **Bidirectional Interpolation across Gaps:** Filling a 30-minute sensor gap using future readings when generating features at $t_0$. *Consequence:* Leaks future glycemic trajectories into historical features.

---

## 3. Track B Splitting Policy (Longitudinal EHR)

In Track B (multi-year electronic health records), health system practices, coding variations, and temporal treatment trends present significant domain shift.

### 3.1 Primary Policy: Temporal Landmark & Site-Level Splitting
- **Landmark Chronological Cutoff:** For multi-year longitudinal cohorts, all training records precede a historical cutoff date $T_{\text{split}}$ (e.g., encounters from 2018–2021 for training; encounters from 2022–2024 for validation and testing). This directly evaluates model robustness against evolving clinical guidelines and new drug approvals.
- **Multi-Site Validation:** Where multi-institution datasets are available (e.g., SIDIAP primary care centers or MIMIC-IV hospital clusters), hold out entire clinical centers or hospital sites to evaluate cross-site transportability.

### 3.2 Prohibited Anti-Patterns in Track B
- **Global Table Shuffling:** Randomly partitioning encounter rows from the same patient across train and test. *Consequence:* The model memorizes patient comorbidity profiles and past $\text{HbA}_{1c}$ levels.
- **Future Lab Contamination:** Imputing missing baseline laboratory values using laboratory assays drawn months after the index date $t_{\text{index}}$.
