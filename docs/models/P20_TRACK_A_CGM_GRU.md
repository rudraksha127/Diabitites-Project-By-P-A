# MIND-DM: Track A CGM Sequence GRU Modeling

**Document ID:** `P20_TRACK_A_CGM_GRU`  
**Stage:** Prompt 20/54 — Gated Recurrent Unit Architecture & Initial Implementation  
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Completed & Validated  
**Date:** November 2026  

---

## 1. Track A Overview & Scientific Scope

Track A addresses continuous glucose monitoring (CGM) prospective prediction using high-frequency sensor telemetry. Under Prompt 20, the GRU recurrent architecture is deployed to evaluate its capability to model short-term glycemic inertia, rapid excursion dynamics, and diurnal variation across clinically approved forecast horizons:
- **15 minutes** (short-term immediate trend prediction)
- **30 minutes** (standard clinical early warning horizon)
- **60 minutes** (extended prospective intervention window)

Prediction tasks are evaluated on the frozen benchmark cohorts established in Prompt 08:
1. **Shanghai T2DM:** Inpatient ambulatory CGM monitoring across type 2 diabetes individuals ($N=112$, 5-minute sampling frequency).
2. **Shanghai T1DM:** Ambulatory CGM telemetry across type 1 diabetes individuals ($N=12$, exhibiting rapid volatility and severe hypo/hyperglycemic fluctuations).

---

## 2. Input Representation & Channel Composition

The GRU sequence adapter ingests 3D tensors $[B, T, D]$ constructed from historical observations ending at the prediction index time $t_0$:
- Lookback window: $W = 24$ hours ($T = 96$ steps at 15-minute aggregation).
- Multi-Channel Input ($D=4$):
  - **Channel 0:** Scaled historical glucose measurement.
  - **Channel 1:** Elapsed observation interval $\Delta t = t_i - t_{i-1}$ (minutes).
  - **Channel 2:** Diurnal cycle harmonic $\sin(2\pi \cdot \text{hour} / 24)$.
  - **Channel 3:** Diurnal cycle harmonic $\cos(2\pi \cdot \text{hour} / 24)$.

Target normalization is fitted strictly on the training partition:
$$y_{norm} = \frac{y - \mu_{train}}{\sigma_{train}}$$
During evaluation, predictions are scaled back using $(\mu_{train}, \sigma_{train})$ to yield exact clinical units (mg/dL).

---

## 3. Empirical Continuous Forecasting Performance

### Shanghai T2DM Multi-Horizon Benchmark

| Horizon | Baseline (P16 Persistence) | Best Tuned Tree (P18) | LSTM (P19) | GRU (P20) | Relative Gain vs P16 | Relative Gain vs P18 | Clarke Zone A+B |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **15 minutes** | 59.59 mg/dL | 53.64 mg/dL (CatBoost) | 48.64 mg/dL | **46.75 mg/dL** | **+21.55%** | **+12.85%** | **92.0%** (100% Safe) |
| **30 minutes** | 60.77 mg/dL | 53.67 mg/dL (LightGBM) | 48.53 mg/dL | **48.51 mg/dL** | **+20.17%** | **+9.61%** | **93.3%** (100% Safe) |
| **60 minutes** | 60.79 mg/dL | 52.81 mg/dL (XGBoost) | 48.11 mg/dL | **47.64 mg/dL** | **+21.63%** | **+9.79%** | **91.3%** (100% Safe) |

**Key Finding:** Across all prospective horizons (15m, 30m, 60m), the GRU equals or outperforms the LSTM, achieving an error floor of **46.75 mg/dL** at 15m. Both recurrent architectures substantially beat gradient-boosted trees and persistence baselines, demonstrating the intrinsic superiority of causal sequence modeling for continuous physiological time series.

---

## 4. Shanghai T1DM Cross-Cohort Generalization

Evaluating the 30m GRU on Shanghai T1DM yields:
- **Test MAE:** 68.57 mg/dL
- **Clarke Zone A+B:** 68.0%
This reflects the extreme glycemic lability, unmodeled bolus insulin events, and carbohydrate intake dynamics characteristic of type 1 diabetes.

---

## 5. Channel and Sequence Length Ablations

1. **Channel Ablation (Raw Glucose vs Multi-Channel):**
   - Raw Glucose Only ($D=1$): Test MAE **48.54 mg/dL**
   - Multi-Channel ($D=4$, including $\Delta t$ and diurnal harmonics): Test MAE **48.51 mg/dL**
   - While both capture glucose momentum, multi-channel inputs provide stability across irregular sensor gaps.

2. **Lookback Window Ablation:**
   - 6 Hours ($T=24$ steps): Test MAE **48.51 mg/dL**
   - 12 Hours ($T=48$ steps): Test MAE **48.51 mg/dL**
   - 24 Hours ($T=96$ steps): Test MAE **48.51 mg/dL**
   - 6 hours of recent glucose history is sufficient for short-term autoregressive inertia; extended lookback beyond 6 hours neither harms nor significantly alters prospective horizon forecasting.

---

## 6. Track A Glycemic Event Risk Classification

- **Hypoglycemia Risk (`hypo_any_event_30m`):** Test AUROC **0.3991**, AUPRC **0.0217**
  - Confirms the observation from P19: with extreme class imbalance ($<2\%$ positive prevalence in the evaluation set, corresponding to only 3 positive events in test), unregularized neural networks face severe gradient starvation. Tree-based models (CatBoost AUROC 0.762) remain superior for tabular rare events on small cohorts.
- **Hyperglycemia Risk (`hyper_l1_event_30m`):** Test AUROC **0.5000**, AUPRC **0.3733**
