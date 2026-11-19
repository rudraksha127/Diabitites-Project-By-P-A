# Objective 02: Robust AI for Irregular, Noisy & Patient-Generated Clinical Data

**Research Target:** To develop robust artificial intelligence models capable of handling irregular, noisy, and patient-generated clinical data while maintaining high diagnostic discrimination, low calibration loss, and safe clinical abstention.

---

## Directory Contents

1. **[`run_objective_02_experiment.py`](./run_objective_02_experiment.py)**  
   Executable Python benchmark script executing synthetic & empirical noise modeling, multi-regime missingness stress tests (`[0%, 5%, 10%, 20%, 30%]`), Data Quality Index (DQI) calculation, and comparative evaluation of imputation strategies vs. Native NaN tree routing.
2. **[`objective_02_noisy_irregular_data.ipynb`](./objective_02_noisy_irregular_data.ipynb)**  
   Interactive Jupyter and Google Colab-compatible notebook with complete step-by-step data generation, noise injection, model training, and Matplotlib/Seaborn visualization panels (F1 degradation curves, DQI abstention rates, confusion matrix heatmaps, and ROC curves).
3. **[`OBJECTIVE_02_BENCHMARK_REPORT.md`](./OBJECTIVE_02_BENCHMARK_REPORT.md)**  
   Comprehensive scientific benchmark report detailing methodology, mathematical formulations, TRIPOD+AI compliance tables, and clinical discussion on sensor artifacts and missingness.
4. **[`objective_02_metrics.json`](./objective_02_metrics.json)**  
   Full deterministic JSON dataset recording empirical scores, confusion matrices, and degradation rates across all tested models and missingness regimes.

---

## Key Benchmark Takeaways

- **Winner Architecture:** **XGBoost with Native NaN Branch Routing** achieved an F1 of **0.8778** and ROC-AUC of **0.9512** under 20% clinical missingness and sensor jitter, outperforming median imputation + Random Forest (F1 0.8372) and Logistic Regression (F1 0.7728).
- **Graceful Degradation:** Between 0% and 30% missingness, XGBoost native routing suffered only a **$-4.77\%$** drop in F1, compared to **$-8.23\%$** for Random Forest and **$-10.48\%$** for Logistic Regression.
- **Safe Clinical Abstention:** The Data Quality Index ($\text{DQI} < 60$) successfully isolated low-fidelity corrupted records, preventing ungrounded clinical decisions.
