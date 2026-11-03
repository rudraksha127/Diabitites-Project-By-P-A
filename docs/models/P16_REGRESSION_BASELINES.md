# MIND-DM — Prompt 16: Continuous Regression & Trajectory Forecasting Baselines

## 1. Regression Framework & Metric Specifications

Continuous glucose forecasting evaluates how accurately a model predicts future interstitial glucose concentrations ($y \in [20, 600]\text{ mg/dL}$) at forward horizons $H \in \{15, 30, 60\}\text{ minutes}$.

### Evaluation Metrics
1. **Mean Absolute Error (MAE)**:
   $$\text{MAE} = \frac{1}{N} \sum_{i=1}^N |y_i - \hat{y}_i| \quad (\text{mg/dL})$$
2. **Root Mean Squared Error (RMSE)**:
   $$\text{RMSE} = \sqrt{\frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2} \quad (\text{mg/dL})$$
3. **Coefficient of Determination ($R^2$)**:
   $$R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$$
4. **Clarke Error Grid Analysis (EGA)**:
   - **Zone A**: Clinically accurate predictions within $20\%$ of reference or both $\le 70\text{ mg/dL}$ (leads to correct treatment).
   - **Zone B**: Benign errors outside $20\%$ that lead to benign or no treatment decisions.
   - **Zones C, D, E**: Clinically erroneous or dangerous predictions leading to overcorrection.

---

## 2. Model Formulations & Operational Assumptions

### 2.1 Persistence Baseline
- Predicts $\hat{y}(t_0 + H) = y(t_0)$.
- Inherent property: Perfect performance at $H \to 0$; degradation rate proportional to intrinsic glucose velocity $|dy/dt|$.

### 2.2 Simple & Weighted Moving Average
- Smooths out white Gaussian sensor measurement noise ($\sigma_{\text{sensor}} \approx 5\text{--}10\text{ mg/dL}$).
- Exponential decay weights ($\lambda = 0.1$) strike an optimal balance between noise suppression and temporal responsiveness.

### 2.3 Linear Trend Extrapolation
- Approximates the first derivative of interstitial glucose.
- Highly effective during steady monotonic rises or falls, but overshoots during inflection points (peaks and nadirs). Enforces hard physiological clamping to $[20.0, 600.0]\text{ mg/dL}$.

### 2.4 Multivariate Linear & Regularized Models
- Leverages historical distribution statistics: trailing mean, minimum, maximum, standard deviation, and time-in-range.
- Ridge regression ($L_2$) stabilizes collinear predictors (`last_glucose` vs `mean_glucose`); Lasso ($L_1$) selects sparse subsets.

### 2.5 Autoregressive AR(p)
- Directly fits historical lags:
  $$\hat{y}_{t_0+H} = c + \sum_{j=1}^p \phi_j y_{t_0 - (j-1)\Delta t}$$
- Order $p = 4$ captures $20\text{ minutes}$ of immediate lagged autocorrelations.
