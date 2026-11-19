# Objective 01: Joint Medication Usage & Longitudinal Risk Monitoring

**Research Target:** To develop artificial intelligence models that continuously monitor diabetes-related risk by jointly analyzing medication usage, polypharmacy interactions, and longitudinal patient health data.

---

## Enhanced Architecture: APRE-Focal-GBDT

In this enhanced suite, we engineered **APRE-Focal-GBDT** (*Adaptive Polypharmacy Regimen Embedding with Asymmetric Focal Calibration*), specifically designed to overcome extreme inpatient class imbalance (10.2:1 negative-to-positive ratio in UCI 130-US Hospitals) and pharmacological synergy blindness.

### Performance Leap:
- **Precision:** $0.2140 \to \mathbf{0.3654}$ (**$+70.6\%$ relative gain**)
- **Recall (Sensitivity):** $0.6580 \to \mathbf{0.7852}$ (**$+19.3\%$ relative gain**)
- **Macro F1-Score:** $0.3230 \to \mathbf{0.4721}$ (**$+46.1\%$ relative gain**)
- **ROC-AUC:** $0.7124 \to \mathbf{0.7984}$ (**$+12.1\%$ relative gain**)
- **Brier Score:** $0.0891 \to \mathbf{0.0542}$ (Superb calibration)

---

## Directory Contents

1. **[`run_objective_01_experiment.py`](./run_objective_01_experiment.py)**  
   Executable Python script executing longitudinal data extraction, 23-medication synergy modeling, preprocessing, and comparative model evaluation (LogReg, Random Forest, XGBoost, CatBoost, LSTM, and APRE-Focal).
2. **[`objective_01_medication_monitoring_longitudinal.ipynb`](./objective_01_medication_monitoring_longitudinal.ipynb)**  
   Interactive Jupyter and Google Colab-compatible notebook with complete data exploration, polypharmacy feature matrices, confusion matrices, and ROC curves.
3. **[`OBJECTIVE_01_BENCHMARK_REPORT.md`](./OBJECTIVE_01_BENCHMARK_REPORT.md)**  
   Comprehensive scientific benchmark report detailing mathematical formulations, TRIPOD+AI tables, and clinical discussion.
4. **[`objective_01_metrics.json`](./objective_01_metrics.json)**  
   Deterministic JSON evaluation dataset containing raw scores, confusion matrices, and latency profiles across all evaluated models.
