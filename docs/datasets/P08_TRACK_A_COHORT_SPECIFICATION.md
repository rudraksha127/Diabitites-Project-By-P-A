# MIND-DM: Track A CGM Cohort Specification & Eligibility Protocol (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-001`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Track:** Track A — Continuous Glucose Monitoring (CGM) Time-Series Intelligence  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Implements selections from [P07_TRACK_A_CGM_PROFILE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TRACK_A_CGM_PROFILE.md) and [P07_TEMPORAL_COVERAGE_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TEMPORAL_COVERAGE_REPORT.md).

---

## 1. Executive Cohort Architecture

Track A establishes the algorithmic foundation for high-frequency continuous glucose time-series forecasting, acute glycemic event alerts, and uncertainty quantification.

To preserve scientific validity, **Type 1 Diabetes (T1D) and Type 2 Diabetes (T2D) cohorts are isolated into two independent experimental tracks**. Naive pooling of T1D and T2D is explicitly prohibited due to radical pathophysiological differences in endogenous insulin secretion, glycemic variability (%CV: 43.89% vs 36.40%), and severe hypoglycemic frequency (TBR < 54 mg/dL: 2.37% vs 0.51%).

```
Track A Cohort Partitioning:
┌────────────────────────────────────────────────────────────────────────┐
│ TRACK A: CONTINUOUS GLUCOSE MONITORING (CGM) TIME-SERIES              │
├───────────────────────────────────┬────────────────────────────────────┤
│ COHORT A1: TYPE 1 DIABETES (T1DM) │ COHORT A2: TYPE 2 DIABETES (T2DM)  │
│ Primary: ShanghaiT1DM (Frozen)    │ Primary: ShanghaiT2DM (Frozen)     │
│ N = 12 patients (16 series)       │ N = 105 patients (109 series)      │
│ 15,695 readings (163.49 days)     │ 112,287 readings (1,169.66 days)   │
│ Target: Brittle Glycemic Control  │ Target: Postprandial & Basal Drift │
└───────────────────────────────────┴────────────────────────────────────┘
```

---

## 2. Participant Eligibility Criteria

### 2.1 Cohort A1: Type 1 Diabetes Mellitus (`ShanghaiT1DM`)

| Criterion Category | Criterion Description | Rationale / Grounding in P07 Evidence |
|---|---|---|
| **Diagnostic Confirmation** | Clinically confirmed Type 1 Diabetes Mellitus based on ADA diagnostic guidelines (autoimmune beta-cell destruction, absolute insulin dependence). | Eliminates phenotypic contamination with latent autoimmune diabetes in adults (LADA) or ketosis-prone T2D. |
| **Minimum Monitoring Duration**| Total continuous monitoring duration $\ge 5.0\text{ days}$ ($\ge 480$ 15-minute epochs). | Ensures sufficient telemetry to capture multiple circadian cycles and postprandial responses. Verified in P07: Mean is 10.22 days (range 6.84–13.91 days). |
| **Window Usability** | $\ge 90.0\%$ valid readings within any historical lookback window $[t_0 - L, t_0]$. | Protects against model training on unrepresentative disconnected intervals. |
| **Hardware Standardization** | Abbott FreeStyle Libre flash glucose monitoring system. | Standardized interstitial enzyme-electrode kinetics and 15-minute factory calibration. |
| **Exclusion Rules** | 1. Telemetry records with unresolvable non-monotonic timestamps.<br>2. Series with $< 5$ days total valid recordings.<br>3. Severe non-physiological sensor movement ($|ΔG| > 75\text{ mg/dL}$ in 15 min with instant disconnect). | Enforces sensor signal validity. Zero participants were excluded from the acquired 16 series. |

### 2.2 Cohort A2: Type 2 Diabetes Mellitus (`ShanghaiT2DM`)

| Criterion Category | Criterion Description | Rationale / Grounding in P07 Evidence |
|---|---|---|
| **Diagnostic Confirmation** | Clinically confirmed Type 2 Diabetes Mellitus (insulin resistance with progressive secretory defect). | Establishes uniform baseline etiology. |
| **Minimum Monitoring Duration**| Total continuous monitoring duration $\ge 5.0\text{ days}$ ($\ge 480$ 15-minute epochs). | Verified in P07: Mean duration is 10.73 days (range 6.50–14.25 days). All 109 series satisfy this requirement. |
| **Window Usability** | $\ge 90.0\%$ valid readings within lookback window $[t_0 - L, t_0]$. | Ensures sequence model continuity. |
| **Hardware Standardization** | Abbott FreeStyle Libre flash glucose monitoring system. | Eliminates cross-device sensor measurement bias. |
| **Exclusion Rules** | 1. Missing clinical baseline metadata (age, sex, BMI).<br>2. Unresolvable timestamp corruption.<br>3. Series with $< 5$ days valid data. | Zero series excluded; all 109 series passed integrity verification. |

---

## 3. Lookback & Prediction Horizon Specifications

All model evaluation is governed by a strict temporal sequence where predictors are drawn strictly from historical observations:

```
[--- Historical Lookback Window (L) ---] |t0 (Index) -> [--- Forecast Horizon (PH) ---]
t0 - 24 hours (96 steps)                  t0            t0 + 15m, 30m, 45m, 60m
```

### 3.1 Historical Lookback Architectures ($L$)
- **Primary / Default Lookback**: $L = 24.0\text{ hours}$ (**96 discrete steps** at 15-minute intervals).
  - *Clinical Rationale*: Captures the full 24-hour circadian cycle, including overnight basal stability, dawn phenomenon, and preceding meal/insulin responses.
- **Ablation Benchmark 1**: $L = 4.0\text{ hours}$ (**16 discrete steps**).
  - *Clinical Rationale*: Evaluates short-term autoregressive dynamics and acute postprandial response curves.
- **Ablation Benchmark 2**: $L = 2.0\text{ hours}$ (**8 discrete steps**).
  - *Clinical Rationale*: Minimal viable sequence for emergency or short-horizon forecasting.

### 3.2 Forecast Prediction Horizons ($PH$)
In clinical practice, advance warning of hypoglycemia or postprandial surges provides actionable lead time:
1. **$PH = 15\text{ minutes}$ (1 step ahead)**: Immediate trajectory verification and sensor drift tracking.
2. **$PH = 30\text{ minutes}$ (2 steps ahead)**: Primary clinical benchmark for rapid carbohydrate rescue (hypoglycemia prevention).
3. **$PH = 45\text{ minutes}$ (3 steps ahead)**: Extended warning window for pre-exercise or pre-sleep safety.
4. **$PH = 60\text{ minutes}$ (4 steps ahead)**: Standard clinical consensus threshold for predictive low-glucose suspend (PLGS) systems.

---

## 4. Formal Prediction Targets & Task Formulations

For every index point $t_0$, two complementary prediction tasks are defined:

### 4.1 Task A1: Continuous Interstitial Glucose Forecasting (Regression)
- **Target Variable**: $\hat{G}(t_0 + PH) \in \mathbb{R}^+$.
- **Ground Truth**: Observed interstitial glucose $G(t_0 + PH)$ in mg/dL.
- **Primary Loss Function**: Mean Squared Error ($\text{MSE}$) and Root Mean Squared Error ($\text{RMSE}$).
- **Clinical Evaluation Metrics**:
  - Continuous Glucose Error Grid Analysis (**CG-EGA**): Zone A (clinically accurate) + Zone B (benign errors) target $\ge 98.0\%$.
  - Mean Absolute Relative Difference (**MARD**): Target $\le 10.0\%$.

### 4.2 Task A2: Acute Glycemic Event Detection (Binary Classification)
Predicting whether an acute clinical event occurs at any point within the forecast window $[t_0, t_0 + PH]$:

| Target Event | Mathematical Definition | Clinical Severity | T1D Event Rate | T2D Event Rate | Evaluation Protocol |
|---|---|---|---|---|---|
| **Hypoglycemia Alert** | $\min_{t \in [t_0, t_0 + PH]} G(t) < 70\text{ mg/dL}$ | High (Autonomic symptoms) | 7.65% | 2.35% | PR-AUC, F1-Score, Sensitivity @ 90% Spec |
| **Severe Hypoglycemia Alert**| $\min_{t \in [t_0, t_0 + PH]} G(t) < 54\text{ mg/dL}$ | Critical (Neuroglycopenia) | 2.37% | 0.51% | PR-AUC, Recall (Zero false negatives prioritized) |
| **Hyperglycemia Alert** | $\max_{t \in [t_0, t_0 + PH]} G(t) > 180\text{ mg/dL}$| Moderate (Osmotic diuresis)| 38.73% | 18.93% | ROC-AUC, Balanced Accuracy |
| **Severe Hyperglycemia Alert**| $\max_{t \in [t_0, t_0 + PH]} G(t) > 250\text{ mg/dL}$| Severe (Ketoacidosis risk) | 14.54% | 3.42% | PR-AUC, Precision, Calibration Error |

---

## 5. Secondary & External Validation Dataset Integration

- **Secondary External Validation Cohort**: **`HUPA-UCM`** (Zenodo, CC-BY-4.0).
  - 12 adult T1D outpatients monitored in Madrid, Spain using Medtronic Enlite and Dexcom G4 sensors.
  - *Evaluation Strategy*: Serves as an independent out-of-distribution benchmark to test whether models trained on Shanghai FreeStyle Libre data can generalize across different sensor hardware, different ethnic populations, and 5-minute sampling frequencies (downsampled to 15 minutes).
- **Blocked Cohort**: **`DiaTrend`** remains **BLOCKED** due to outstanding PhysioNet DUA credentials. It will not be integrated into Track A experiments until formal credentialing is completed.

---

## 6. Audit Trail & Configuration Linkage

- Machine-Readable Freeze Config: [`configs/datasets/track_a_experimental_freeze.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/track_a_experimental_freeze.yaml)
- Master Selection Matrix: [`docs/datasets/P08_DATASET_SELECTION_MATRIX.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_DATASET_SELECTION_MATRIX.md)
- Prediction Protocol: [`docs/datasets/P08_PREDICTION_WINDOW_PROTOCOL.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_PREDICTION_WINDOW_PROTOCOL.md)
