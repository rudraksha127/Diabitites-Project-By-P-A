# MIND-DM — Prompt 15: Prediction Index Policy, Lookback & Horizon Specification

## 1. The Causal Index-Time Imperative

In healthcare predictive modeling, temporal correctness is non-negotiable:

> **At prediction index timestamp $t_0$, the model is granted access strictly and exclusively to clinical observations recorded at or before $t_0$.**

Violating index-time boundaries by including subsequent measurements or retrospective outcomes creates catastrophic target leakage.

```
       HISTORICAL LOOKBACK WINDOW [t0 - W, t0]        PREDICTION INDEX (t0)     PROSPECTIVE OUTCOME HORIZON (t0, t0 + H]
=======================================================> | =========================================================>
  All observations satisfy: t <= t0, tau <= 0            |       All targets evaluated strictly at: t > t0
```

---

## 2. Event Time, Recorded Time & Administrative Cutoff

To prevent subtle temporal leakage caused by documentation delays:
1. **Event Time ($t_{\text{event}}$)**: When the biological phenomenon occurred (e.g., CGM sensor measurement).
2. **Recorded Time ($t_{\text{recorded}}$)**: When the measurement was uploaded or persisted into the EHR.
3. **MIND-DM Causal Invariant**: A measurement is admitted into the historical feature set if and only if:
   $$t_{\text{event}} \le t_0 \quad \wedge \quad t_{\text{recorded}} \le t_0$$
   Where recorded time is absent, event time serves as the index anchor with conservative margin.

---

## 3. Lookback Windows & Forecast Horizons Matrix

| Track | Task Family | Historical Lookback ($W$) | Prediction Index ($t_0$) | Prospective Horizon ($H$) | Tolerance Policy ($\pm \delta$) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Track A** | Glucose Regression (A1) | 96 steps (24.0h) | Window Terminus | 15m, 30m, 60m | $\pm 5.0$m (15m/30m), $\pm 7.5$m (60m) |
| **Track A** | Trajectory Forecasting (A2) | 96 steps (24.0h) | Window Terminus | 60m (4 steps: 15, 30, 45, 60m) | $\pm 5.0$m per step |
| **Track A** | Hypo / Hyperglycemia (A3/A4) | 96 steps (24.0h) | Window Terminus | 30m and 60m windows | Continuous monitoring window |
| **Track A** | CGM Summary Metrics (A5) | 96 steps (24.0h) | Window Terminus | 2.0h and 4.0h windows | $\ge 70\%$ valid coverage required |
| **Track B** | Severe Glycemic Control (B3) | Pre-admission History | Inpatient Admission | Entire Inpatient Stay (1–14 days) | In-hospital episode duration |
| **Track B** | 30-Day Readmission (B4) | Complete Hospitalization | Inpatient Discharge | 30 Days Post-Discharge | Exact 30-day administrative window |

---

## 4. Sliding Window Stride & Patient-Level Clustering

In Track A continuous telemetry:
- **Stride ($S$)**: 4 steps (1 hour) between successive prediction indices $t_0$.
- **Window Overlap**: Successive 24-hour windows share $92$ of $96$ historical steps ($95.8\%$ overlap).
- **Patient Dependence Invariant**: Overlapping prediction windows from the same patient **must never be treated as independent identically distributed (i.i.d.) observations**.
- **Clustered Evaluation Requirement**:
  1. All windows for patient $P$ remain strictly isolated within a single split ($\mathcal{P}_{\text{train}}, \mathcal{P}_{\text{val}}, \mathcal{P}_{\text{test}}$).
  2. In evaluation (Prompt 17+), standard errors and confidence intervals must be computed using **patient-clustered bootstrapping** or Generalized Estimating Equations (GEE).
