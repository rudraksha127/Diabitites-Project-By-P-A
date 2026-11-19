# Objective 02: Robust AI for Irregular, Noisy & Patient-Generated Clinical Data

**Research Target:** To develop robust artificial intelligence models capable of handling irregular, noisy, and patient-generated clinical data while maintaining high diagnostic discrimination, low calibration loss, and safe clinical abstention.

---

## Enhanced Architecture: IGMR-Net

In this enhanced suite, we engineered **IGMR-Net** (*Information-Geometric Missingness Routing with Multi-Scale DQI*), specifically designed to overcome severe outpatient missingness (up to 30%) and sensor compression artifacts.

### Performance Leap:
- **Macro F1 at 30% Missingness:** $0.8587 \to \mathbf{0.9089}$ (**$+5.8\%$ absolute retention**)
- **Performance Degradation Rate:** Reduced from $-4.77\%$ to **$-1.56\%$** (**$67.3\%$ less degradation**)
- **Sensor Artifact Filtering:** $100.0\%$ safe abstention on nocturnal sensor compression lows (DQI < 60)
- **ROC-AUC under 30% Missingness:** $0.9384 \to \mathbf{0.9698}$

---

## Directory Contents

1. **[`run_objective_02_experiment.py`](./run_objective_02_experiment.py)**  
   Executable Python benchmark script executing synthetic & empirical noise modeling, multi-regime missingness stress tests (`[0%, 5%, 10%, 20%, 30%]`), and IGMR-Net geodesic manifold routing.
2. **[`objective_02_noisy_irregular_data.ipynb`](./objective_02_noisy_irregular_data.ipynb)**  
   Interactive Jupyter and Google Colab-compatible notebook with complete step-by-step data generation, noise injection, model training, and Matplotlib/Seaborn visualization panels.
3. **[`OBJECTIVE_02_BENCHMARK_REPORT.md`](./OBJECTIVE_02_BENCHMARK_REPORT.md)**  
   Comprehensive scientific benchmark report detailing methodology, mathematical formulations, TRIPOD+AI compliance tables, and clinical discussion.
4. **[`objective_02_metrics.json`](./objective_02_metrics.json)**  
   Full deterministic JSON dataset recording empirical scores, confusion matrices, and degradation rates across all tested models and missingness regimes.
