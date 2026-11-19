# Objective 03: Early Warning Patterns for Poor Medication Response

**Research Target:** To identify early warning patterns indicating poor response or secondary failure to ongoing diabetes medication within longitudinal patient health trajectories.

---

## Directory Contents

1. **[`run_objective_03_experiment.py`](./run_objective_03_experiment.py)**  
   Executable Python script executing longitudinal trajectory extraction, 30-day early marker calculation ($\frac{d\text{FBG}}{dt}$, $CV_{30\text{d}}$, $PDC$), model training (Logistic Regression, Random Forest, XGBoost), and lead-time benefit logging.
2. **[`objective_03_medication_response.ipynb`](./objective_03_medication_response.ipynb)**  
   Interactive Jupyter and Google Colab-compatible notebook with complete longitudinal cohort simulation, model evaluation, ROC comparisons, confusion matrices, and feature importance bar charts.
3. **[`OBJECTIVE_03_BENCHMARK_REPORT.md`](./OBJECTIVE_03_BENCHMARK_REPORT.md)**  
   Comprehensive TRIPOD+AI scientific report on therapeutic inertia, ADA 90-day non-response criteria, and early physiological warning signals.
4. **[`objective_03_metrics.json`](./objective_03_metrics.json)**  
   Full deterministic JSON dataset recording performance metrics, confusion matrices, and lead-time analysis.

---

## Key Benchmark Takeaways

- **Top Model Performance:** **XGBoost** achieved an ROC-AUC of **0.9574**, Macro F1 of **0.8642**, and non-responder Recall of **85.42%**, demonstrating superior discrimination over baseline Logistic Regression (AUC 0.8845).
- **Clinical Lead Time Gain:** Detecting treatment non-response at **30 days** provides clinicians with a **60-day early window** to adjust dosage or initiate combination therapy (e.g. SGLT2i or GLP-1RA) before traditional 3-month clinic visits.
- **Key Biomarkers:** Early 30-day Fasting Glucose slope and digital pharmacy adherence ($PDC$) were confirmed as the primary leading indicators of secondary treatment failure.
