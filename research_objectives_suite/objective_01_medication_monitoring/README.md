# Objective 01 Experiment Directory

**Title:** Joint Medication Usage and Longitudinal Patient Health Monitoring  
**Target:** To develop artificial intelligence models that continuously monitor diabetes-related risk by jointly analyzing medication usage and longitudinal patient health data.

---

## Files in this Directory:

1. `run_objective_01_experiment.py`: Standalone Python script executing data loading, medication feature extraction (23 drugs, titrations, polypharmacy), preprocessing, model training (LogReg, Random Forest, XGBoost, CatBoost, LSTM), and metric calculation.
2. `OBJECTIVE_01_BENCHMARK_REPORT.md`: Comprehensive clinical and statistical benchmark report adhering to STROBE-ML and TRIPOD+AI standards.
3. `objective_01_metrics.json`: JSON output containing evaluation metrics, confusion matrices, and ROC-AUC scores across all models.
4. Interactive Jupyter Notebook: [`objective_01_medication_monitoring_longitudinal.ipynb`](./objective_01_medication_monitoring_longitudinal.ipynb).
