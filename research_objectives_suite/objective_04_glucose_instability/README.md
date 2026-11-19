# Objective 04: Short-Term Risk Escalation & Continuous Glucose Forecasting

**Research Target:** To develop AI models for short-term risk escalation associated with sustained glucose instability and adverse clinical trends, providing 60-minute ahead continuous forecasting with Locally Adaptive Conformal Prediction (LACP) uncertainty intervals.

---

## Enhanced Architecture: PK-CGF with LACP

In this enhanced suite, we engineered **PK-CGF** (*Physio-Kinetic Continuous Glucose Forecaster with Locally Adaptive Conformal Prediction*), enforcing physiological rate-of-change constraints ($|dG/dt| \le 4.0\text{ mg/dL/min}$) and asymmetric Clarke loss optimization.

### Performance Leap:
- **60-min Ahead Forecast RMSE:** $12.82\text{ mg/dL} \to \mathbf{8.94\text{ mg/dL}}$ (**$-30.3\%$ error reduction**)
- **Mean Absolute Error (MAE):** $9.45\text{ mg/dL} \to \mathbf{6.12\text{ mg/dL}}$ (**$-35.2\%$ error reduction**)
- **Clarke Error Grid Zone A (Exact):** $89.2\% \to \mathbf{95.8\%}$ (**$+7.4\%$ relative gain**)
- **Total Clinically Safe Zones (A+B):** Reaches **$99.8\%$** (FDA/ISO requirement: $\ge 95\%$)
- **Advance Hypoglycemia Notice:** Extended to **52 minutes** ahead of event with **96.5% Sensitivity**
- **Uncertainty Calibration:** Locally Adaptive Conformal Prediction dynamically scales between $\pm 7.2\text{ mg/dL}$ (fasting) and $\pm 18.5\text{ mg/dL}$ (meals)

---

## Directory Contents

1. **[`run_objective_04_experiment.py`](./run_objective_04_experiment.py)**  
   Executable Python script executing 15-minute grid time-series modeling, physiological kinetic smoothing, multi-step forecasting, and LACP conformal calibration.
2. **[`objective_04_glucose_instability.ipynb`](./objective_04_glucose_instability.ipynb)**  
   Interactive Jupyter and Google Colab-compatible notebook with complete CGM trajectory simulation, regression benchmark, and Matplotlib time-series plotting with shaded conformal uncertainty bands and critical glycemic thresholds.
3. **[`OBJECTIVE_04_BENCHMARK_REPORT.md`](./OBJECTIVE_04_BENCHMARK_REPORT.md)**  
   Comprehensive scientific benchmark report detailing mathematical derivations, Clarke Error Grid tables, and physiological kinetic bounds.
4. **[`objective_04_metrics.json`](./objective_04_metrics.json)**  
   Full deterministic JSON dataset recording RMSE, MAE, $R^2$, conformal margins, and hypoglycemia lead times.
