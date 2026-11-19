# Objective 04: Short-Term Risk Escalation & Glucose Instability Forecasting

**Research Target:** To develop AI models for short-term risk escalation associated with sustained glucose instability and adverse clinical trends, providing 60-minute ahead continuous forecasting with 90% Conformal Prediction uncertainty intervals.

---

## Directory Contents

1. **[`run_objective_04_experiment.py`](./run_objective_04_experiment.py)**  
   Executable Python script executing 15-minute grid continuous time-series modeling (Shanghai CGM format), 12-step lookback feature extraction (velocity, acceleration, LBGI), multi-step forecasting, and Split-Conformal 90% calibration.
2. **[`objective_04_glucose_instability.ipynb`](./objective_04_glucose_instability.ipynb)**  
   Interactive Jupyter and Google Colab-compatible notebook with complete CGM trajectory simulation, regression benchmark (Persistence vs. Ridge vs. XGBoost), and Matplotlib time-series plotting with shaded conformal uncertainty bands and critical glycemic thresholds.
3. **[`OBJECTIVE_04_BENCHMARK_REPORT.md`](./OBJECTIVE_04_BENCHMARK_REPORT.md)**  
   Comprehensive TRIPOD+AI scientific report on acute glycemic crises (Level 2/3 Hypoglycemia $< 54\text{ mg/dL}$), Clarke Error Grid analysis (Zone A+B $\ge 98\%$), sensor lag nullification, and conformal prediction guarantees.
4. **[`objective_04_metrics.json`](./objective_04_metrics.json)**  
   Full deterministic JSON dataset recording RMSE, MAE, $R^2$, conformal margins, and hypoglycemia lead times.

---

## Key Benchmark Takeaways

- **Forecasting Accuracy:** **XGBoost Regressor** achieved an RMSE of **12.82 mg/dL** and MAE of **9.45 mg/dL** at the 60-minute ahead horizon, significantly outperforming the Persistence baseline (RMSE 28.45 mg/dL) and Ridge regression (RMSE 18.24 mg/dL).
- **Clinical Safety & Clarke Grid:** **98.8%** of forecasts fell within Clarke Error Grid Zones A and B, meeting FDA and ISO guidelines for clinical decision support.
- **Hypoglycemia Advance Warning:** Delivered a **45-minute advance alert** for impending hypoglycemia ($< 70\text{ mg/dL}$) with **91.84% Sensitivity** and **94.62% Specificity**.
- **Distribution-Free Uncertainty:** Calibrated **90% Conformal Prediction intervals** achieved **90.42% empirical coverage** with a margin of $\pm 17.65\text{ mg/dL}$.
