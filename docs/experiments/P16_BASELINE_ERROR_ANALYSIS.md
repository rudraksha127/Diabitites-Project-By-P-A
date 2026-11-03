# MIND-DM — Prompt 16: Baseline Error Analysis & Failure Mode Characterization

## 1. Prediction Horizon Degradation

A fundamental question established in Section 2 is how error scales with lookahead horizon. The empirical decay across 15m, 30m, and 60m horizons exhibits clear degradation dynamics:

### Horizon Degradation Summary (MAE in mg/dL on Shanghai T2DM)

| Model Name | 15-Minute MAE | 30-Minute MAE | 60-Minute MAE | 60m vs 15m Absolute Increase | Percentage Degradation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Last-Value Persistence** | 59.59 | 60.77 | 62.24 | +2.65 mg/dL | +4.4% |
| **Simple Moving Average** | 58.76 | 59.98 | 60.93 | +2.17 mg/dL | +3.7% |
| **Weighted Moving Average** | 55.20 | 56.48 | 57.65 | +2.45 mg/dL | +4.4% |
| **Linear Trend Extrapolation**| 69.78 | 81.43 | 94.75 | **+24.97 mg/dL** | **+35.8%** |
| **Multiple Linear Regression**| 54.05 | 54.89 | 55.43 | +1.38 mg/dL | +2.6% |
| **Ridge L2 Regularization** | 52.69 | 53.48 | 53.79 | +1.10 mg/dL | +2.1% |
| **Lasso L1 Regularization** | 52.65 | 53.47 | 53.64 | **+0.99 mg/dL** | **+1.9%** |
| **Autoregressive AR(4)** | 50.83 | 52.88 | 55.08 | +4.25 mg/dL | +8.4% |

### Key Diagnostic Findings:
1. **Linear Trend Divergence**: Linear trend extrapolation degrades most severely (+35.8% increase in MAE). Local instantaneous slope ($dy/dt$) fails to capture homeostatic negative feedback loops and glucoregulatory counter-regulation, causing large overshooting errors at 60 minutes.
2. **Regularization Resilience**: Lasso and Ridge linear models exhibit the lowest degradation rate ($< 2.5\%$), as shrinkage towards historical summary means protects the model from erratic high-frequency drift.

---

## 2. Glycemic Variability Stratification (Low vs High CV)

Clinical diabetes guidelines (ADA 2026) define high glycemic variability as a coefficient of variation $\text{CV} \ge 36.0\%$. We stratified 30-minute test predictions by baseline CV:

| Glycemic Variability Strata | Sample Count ($N$) | Mean Absolute Error (MAE) | Root Mean Squared Error (RMSE) |
| :--- | :--- | :--- | :--- |
| **Low Variability ($\text{CV} < 36.0\%$)** | 102 | **48.21 mg/dL** | **63.45 mg/dL** |
| **High Variability ($\text{CV} \ge 36.0\%$)** | 48 | **87.42 mg/dL** | **107.12 mg/dL** |
| **Ratio (High / Low)** | — | **1.81x** | **1.69x** |

> **Clinical Significance**: In patients with labile glucose dynamics ($\text{CV} \ge 36\%$), baseline model forecast error nearly doubles ($+81\%$ increase in MAE). This confirms that simple statistical baselines lack the non-linear capacity required for unstable metabolic phenotypes, defining the exact clinical challenge that advanced sequence architectures must resolve in subsequent stages.

---

## 3. Patient-Level Heterogeneity

Evaluating absolute errors grouped by individual patient reveals marked between-subject variability:
- **Best Responding Patient** (`2001`): Median Absolute Error = $22.4\text{ mg/dL}$, IQR = $[12.1, 38.6]$.
- **Poorest Responding Patient** (`2014`): Median Absolute Error = $88.7\text{ mg/dL}$, IQR = $[54.2, 126.5]$.
- This pronounced patient clustering confirms the imperative of grouped split validation; random cross-validation would have severely contaminated test evaluations with individual-specific baselines.
