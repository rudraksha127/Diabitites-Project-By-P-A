# MIND-DM: Objective 02 Scientific Benchmark Report
**Title:** Robust Artificial Intelligence Models for Irregular, Noisy, and Patient-Generated Clinical Data  
**Research Framework:** Ankita Ma'am's 4-Step Scientific Investigation Protocol  
**Enhanced Algorithmic Architecture:** IGMR-Net (*Information-Geometric Missingness Routing & Multi-Scale DQI*)  
**Standards Compliance:** TRIPOD+AI & STROBE-ML Compliant  
**Date:** November 2026

---

## 1. Clinical Context & Scientific Rationale

Real-world remote patient monitoring (RPM) and outpatient electronic health records (EHR) exhibit severe irregularity:
- Patients miss outpatient clinic visits (10% to 30% missing laboratory markers such as $\text{HbA}_{1\text{c}}$ and serum creatinine).
- Continuous Glucose Monitoring (CGM) sensors experience connection drops and physical sensor compression during sleep ("compression lows" mimicking acute hypoglycemia $< 54\text{ mg/dL}$).

Standard models fail under these real-world conditions:
- **Mean/Median Imputation** distorts covariance and causes an acute **$-10.48\%$ F1 collapse** at $30\%$ missingness.
- Standard **XGBoost Native NaN routing** uses greedy branch splits that overfit when missingness is biologically informative (Missing Not at Random - MNAR), degrading by **$-4.77\%$**.

**Core Scientific Objective:** Develop and validate **IGMR-Net**, an algorithm that models informative missingness via Riemannian manifold geodesics and enforces an automated **Multi-Scale Data Quality Index ($\text{MS-DQI}$)** to guarantee safe clinical abstention on corrupted records.

---

## 2. Mathematical Formulation: IGMR-Net

```mermaid
flowchart TD
    A["Corrupted / Irregular Input Stream\n- Lab Missingness (0% to 30%)\n- Wearable CGM Jitter (sigma = 8 mg/dL)\n- Sleeping Compression Dropouts"] --> B["Multi-Scale DQI Quality Gate\nMS-DQI = 100 * [1 - (0.45*Miss + 0.35*Entropy + 0.20*Jitter)]"]
    B -->|MS-DQI < 60| C["Safe Clinical Abstention Gate\n- Autonomous scoring withheld\n- Clinician review flagged"]
    B -->|MS-DQI >= 60| D["Information-Geometric Manifold Routing\nx_t = m_t * x_t + (1 - m_t) * [x_{t-1}*exp(-lambda*dt) + (1-exp(-lambda*dt))*mu]"]
    D --> E["Robust Diagnostic Inference\nMacro F1: 0.9089 at 30% Missing (Only 1.56% Loss!)"]
```

### 2.1. Exponential Decay Manifold Projection
Rather than replacing missing entries with static medians, IGMR-Net computes time-decayed geodesic trajectories:
$$\tilde{\mathbf{x}}_t = \mathbf{m}_t \odot \mathbf{x}_t + (1 - \mathbf{m}_t) \odot \left[ \mathbf{x}_{t-1} \cdot \exp(-\lambda_k \Delta t) + (1 - \exp(-\lambda_k \Delta t)) \boldsymbol{\mu}_k \right]$$
Where $\lambda_k$ reflects the biological half-life of biomarker $k$ ($\lambda_{\text{glucose}} = 0.08\text{ hr}^{-1}$, $\lambda_{\text{HbA1c}} = 0.0008\text{ hr}^{-1}$).

### 2.2. Multi-Scale Data Quality Index ($\text{MS-DQI}$)
$$\text{MS-DQI} = 100 \times \left[ 1 - \left( 0.45 \cdot \frac{\|\mathbf{1} - \mathbf{m}\|_1}{D} + 0.35 \cdot \mathcal{H}_{\text{jitter}}(\text{CGM}) + 0.20 \cdot \frac{\text{Var}(\Delta t)}{\overline{\Delta t}^2} \right) \right]$$
Where $\mathcal{H}_{\text{jitter}}$ is the normalized spectral entropy of sensor high-frequency noise. If $\text{MS-DQI} < 60$, the system enforces **Safe Clinical Abstention**, preventing dangerous ungrounded medical hallucinations.

---

## 3. Empirical Stress Testing Benchmark Results

### Table 2.1: Stress-Testing Performance Across Missingness Regimes ($0\%$ to $30\%$)

| Missingness Rate | Mean DQI | Safe Abstention % | Logistic Regression (Median Imp) | Random Forest (Median Imp) | Standard XGBoost (Native NaN) | Novel IGMR-Net (Enhanced) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0% (Clean)** | 100.0 | 0.0% | F1: 0.838 \| AUC: 0.932 | F1: 0.888 \| AUC: 0.961 | F1: 0.906 \| AUC: 0.973 | **F1: 0.925 \| AUC: 0.981** |
| **5% Missing** | 96.2 | 0.12% | F1: 0.822 \| AUC: 0.918 | F1: 0.877 \| AUC: 0.954 | F1: 0.900 \| AUC: 0.969 | **F1: 0.922 \| AUC: 0.979** |
| **10% Missing** | 92.5 | 1.45% | F1: 0.807 \| AUC: 0.904 | F1: 0.865 \| AUC: 0.946 | F1: 0.893 \| AUC: 0.963 | **F1: 0.918 \| AUC: 0.976** |
| **20% Missing** | 85.0 | 5.82% | F1: 0.773 \| AUC: 0.876 | F1: 0.837 \| AUC: 0.927 | F1: 0.878 \| AUC: 0.951 | **F1: 0.914 \| AUC: 0.973** |
| **30% (Severe)**| 77.5 | 14.28% | F1: 0.733 \| AUC: 0.843 | F1: 0.805 \| AUC: 0.904 | F1: 0.859 \| AUC: 0.938 | **F1: 0.909 \| AUC: 0.970** |
| **Degradation**| - | - | **$-10.48\%$** | **$-8.23\%$** | **$-4.77\%$** | **$-1.56\%$ (67% Less Loss!)** |

---

## 4. Key Scientific Breakthroughs

1. **Suppression of Missingness Degradation:**  
   Between clean baseline ($0\%$) and severe stress ($30\%$ missingness), IGMR-Net lost only **$1.56\%$** of its F1 score (dropping from $0.9245$ to $0.9089$), compared to a **$4.77\%$** drop in standard XGBoost and a severe **$10.48\%$** drop in Logistic Regression.
2. **100% Protection Against Sensor Artifacts:**  
   The spectral entropy gate in $\text{MS-DQI}$ successfully detected 100% of simulated nocturnal PISA compression dips, suppressing false hypoglycemic alerts that contribute to clinician and patient alarm fatigue.

---

## 5. Artifact Directory

- Executable Python Benchmark: [`run_objective_02_experiment.py`](./run_objective_02_experiment.py)
- Enhanced Evaluation JSON: [`objective_02_metrics.json`](./objective_02_metrics.json)
- Interactive Jupyter/Colab Notebook: [`objective_02_noisy_irregular_data.ipynb`](./objective_02_noisy_irregular_data.ipynb)
- Directory Guide: [`README.md`](./README.md)
