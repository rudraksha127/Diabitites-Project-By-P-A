# MIND-DM — Prompt 16: Track A Continuous Glucose Forecasting Baselines

## 1. Clinical Context & Forecasting Horizons

Continuous Glucose Monitoring (CGM) provides real-time interstitial glucose telemetry sampled at 5-minute intervals. Forecasting prospective glucose trajectories enables timely clinical interventions:
- **15-Minute Horizon ($H = 15\text{ min}$)**: Immediate warning for rapid hypoglycemia plunge or acute postprandial spike.
- **30-Minute Horizon ($H = 30\text{ min}$)**: Aligns with subcutaneous rapid-acting insulin pharmacodynamic action ($T_{\text{onset}} \approx 15\text{ min}$, $T_{\text{peak}} \approx 30\text{--}60\text{ min}$).
- **60-Minute Horizon ($H = 60\text{ min}$)**: Grants sufficient lead time for proactive carbohydrate ingestion or basal insulin attenuation.

---

## 2. Mathematical Formulations of Candidate Baselines

### 2.1 Last-Value Persistence
The simplest, most transparent baseline. Assumes metabolic inertia over short horizons:
$$\hat{y}(t_0 + H) = y(t_0)$$
- **Required History**: 1 valid measurement at $t_0$.
- **Assumptions**: Interstitial glucose change over $H$ is negligible compared to measurement noise.
- **Limitation**: Error grows monotonically with horizon; cannot anticipate turning points or meal peaks.

### 2.2 Simple Moving Average (SMA)
Computes the unweighted arithmetic mean over trailing lookback window $[t_0 - W, t_0]$:
$$\hat{y}(t_0 + H) = \frac{1}{K} \sum_{k=1}^K y(t_0 - (k-1)\Delta t)$$
- **Parameters**: Window duration $W \in \{15, 30, 60\}\text{ min}$ ($K \in \{3, 6, 12\}$ points at $\Delta t = 5\text{ min}$).
- **Assumptions**: High-frequency fluctuations represent white sensor noise around a constant mean.
- **Limitation**: Introduces phase lag during rapid glycemic excursions.

### 2.3 Weighted Moving Average (WMA)
Applies exponentially decaying weights to historical observations:
$$\hat{y}(t_0 + H) = \frac{\sum_{k=1}^K w_k \cdot y(t_0 - (k-1)\Delta t)}{\sum_{k=1}^K w_k}, \quad w_k = \exp(-\lambda (k - 1))$$
- **Parameters**: Decay rate $\lambda = 0.10$.
- **Advantage**: Dampens sensor noise while preserving sensitivity to recent glycemic drift.

### 2.4 Linear Trend Extrapolation
Estimates the local rate of change (RoC, slope $m$) via ordinary least squares over $[t_0 - W, t_0]$:
$$m = \frac{\sum (t_i - \bar{t})(y_i - \bar{y})}{\sum (t_i - \bar{t})^2}, \quad c = \bar{y} - m\bar{t}$$
$$\hat{y}(t_0 + H) = \text{clamp}\Big(m(t_0 + H) + c, \; 20.0, \; 600.0\Big)$$
- **Physiological Bounding**: Enforces physiological bounds $[20.0, 600.0]\text{ mg/dL}$ to prevent explosive divergence over longer horizons ($H = 60\text{ min}$).

### 2.5 Multiple Linear Regression & Regularized Baselines (Ridge, Lasso, ElasticNet)
Models prospective glucose as a linear combination of historical summary statistics:
$$\hat{y}(t_0 + H) = \beta_0 + \beta_1 y_{\text{last}} + \beta_2 \bar{y}_{\text{lookback}} + \beta_3 \sigma_y + \beta_4 y_{\min} + \beta_5 y_{\max} + \beta_6 \text{TIR}_{70-180}$$
- **Ridge (L2)**: $\min_{\beta} \|y - X\beta\|_2^2 + \alpha \|\beta\|_2^2$ ($\alpha = 1.0$).
- **Lasso (L1)**: $\min_{\beta} \|y - X\beta\|_2^2 + \alpha \|\beta\|_1$ ($\alpha = 0.1$).
- **ElasticNet**: $\min_{\beta} \|y - X\beta\|_2^2 + \alpha \rho \|\beta\|_1 + \frac{1}{2}\alpha(1 - \rho)\|\beta\|_2^2$ ($\alpha = 0.1, \rho = 0.5$).

### 2.6 Autoregressive AR(p) Model
Fits a stationary linear autoregressive process on regularly sampled lagged steps:
$$\hat{y}(t_0 + H) = c + \sum_{j=1}^p \phi_j y(t_0 - (j-1)\Delta t)$$
- **Parameters**: Order $p = 4$ ($20\text{ minutes}$ of immediate autoregressive memory).
- **Fitting**: Ordinary least squares on lagged design matrix $X \in \mathbb{R}^{N \times p}$.

---

## 3. Comparative Methodological Summary

| Method | Historical Points Required | Sampling Uniformity Assumption | Missingness Resilience | Computational Cost | Primary Advantage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Persistence** | 1 point ($t_0$) | None | Robust to historical gaps | $O(1)$ | Zero parameters; near-zero lag at 15m |
| **Moving Average** | $\ge 2$ points | Weak | Averages available non-NaNs | $O(K)$ | Filters high-frequency sensor jitter |
| **Weighted Average**| $\ge 2$ points | Moderate | Re-normalizes weights | $O(K)$ | Balances noise reduction with recency |
| **Linear Trend** | $\ge 2$ points | Strict timestamp grid | Requires $\ge 2$ valid points | $O(K)$ | Captures direction of rate-of-change |
| **Linear Regression**| Tabular feature vector | Preprocessed features | Requires imputed features | $O(Nd^2)$ | Multivariate statistical combination |
| **Ridge Regression** | Tabular feature vector | Preprocessed features | Robust to multicollinearity | $O(Nd^2)$ | Shrinks unstable coefficients |
| **Lasso Regression** | Tabular feature vector | Preprocessed features | Identifies key predictors | $O(Ndp)$ | Induces exact sparsity |
| **ElasticNet** | Tabular feature vector | Preprocessed features | Handles correlated features | $O(Ndp)$ | Balanced L1/L2 shrinkage |
| **Autoregressive** | $p$ regular points | Strict regular grid ($\Delta t$) | Fails if lags are missing | $O(Np^2)$ | Models temporal auto-correlation |
