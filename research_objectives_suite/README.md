# MIND-DM: Research Objectives & Scientific Investigation Suite
**Multidisciplinary AI Research Program for Longitudinal Diabetes Clinical Decision Support**  
*Structured according to the Research Framework & Scientific Investigation Methodology of Ankita Ma'am*

---

## 1. Executive Overview & Research Charter

The **MIND-DM (*Medication-Aware Longitudinal Diabetes Management*)** research suite addresses the critical clinical gap in adult Type 2 Diabetes Mellitus (T2DM): moving beyond episodic glycemic snapshots toward continuous, longitudinal, and medication-aware risk trajectory estimation.

This dedicated suite compiles the experimental code, interactive Jupyter/Colab notebooks, benchmark evaluation reports, and multi-dataset cross-validation results across all **5 Core Research Objectives**:

```
research_objectives_suite/
├── README.md                                      <-- (This master index & research synthesis)
├── ENHANCED_CUSTOM_ALGORITHMS_AND_BENCHMARKS.md  <-- (Novel Custom Algorithm Formulations & Upgrades)
├── COMPARATIVE_ANALYSIS_AND_VISUAL_BENCHMARKS.md <-- (Traditional vs. MIND-DM Facts, Figures & Charts)
├── CROSS_DATASET_BENCHMARK_MATRIX.md             <-- (Unified performance across DS1–DS6)
├── enhanced_benchmarks_metrics.json              <-- (Deterministic JSON metrics across all novel algos)
├── run_enhanced_benchmarks.js                    <-- (Automated runner for enhanced benchmarks)
├── generate_enhanced_visualizations.js           <-- (Publication SVG vector chart generator)
├── visualizations/                               <-- (High-resolution publication vector graphics)
│   ├── bar_chart_performance_comparison.svg
│   ├── donut_chart_clarke_error_grid.svg
│   ├── donut_chart_medication_failure_causes.svg
│   ├── bar_chart_missingness_degradation.svg
│   ├── bar_chart_latency_speedup.svg
│   ├── enhanced_radar_chart_algorithm_comparison.svg
│   ├── enhanced_bar_chart_before_after.svg
│   └── enhanced_cgm_conformal_dynamics.svg
├── colab_notebooks/                              <-- (Reference Google Colab notebooks from research team)
│   ├── 01_kaggle_diabetes_missingness_stress_test.ipynb
│   └── 02_mimic_iv_inpatient_mortality_evaluation.ipynb
├── objective_01_medication_monitoring/           <-- (O1: Joint Medication & Longitudinal Trajectories)
├── objective_02_noisy_irregular_data/            <-- (O2: Irregular, Noisy & Patient-Generated Data)
├── objective_03_medication_response/             <-- (O3: Early Warning Patterns for Medication Failure)
├── objective_04_glucose_instability/             <-- (O4: Short-Term Risk Escalation & CGM Forecasting)
└── objective_05_decision_awareness_integration/  <-- (O5: Digital Clinical Decision Support Engine)
```

---

## 2. Core Research Objectives Directory

| Objective | Title | Primary Clinical Challenge | Target Outcome & Enhanced Novel Algorithm | Directory Link |
| :--- | :--- | :--- | :--- | :--- |
| **Objective 1** | **Joint Medication & Longitudinal Trajectory Monitoring** | Inpatient & outpatient longitudinal risk under complex multi-drug regimens | Continuous risk scoring with Pharmacological Synergy Tensor (**APRE-Focal-GBDT**, Precision +70.6%, ROC-AUC 0.798 on UCI 130, 0.942 on Outpatient) | [`objective_01_medication_monitoring/`](./objective_01_medication_monitoring/) |
| **Objective 2** | **Robust AI for Irregular, Noisy & Patient Data** | Missing CGM epochs, sensor noise, PISA compression, and outpatient reporting lag | Manifold Geodesic Routing + Multi-Scale DQI safe abstention (**IGMR-Net**, F1 0.909 under 30% missing, only 1.56% degradation) | [`objective_02_noisy_irregular_data/`](./objective_02_noisy_irregular_data/) |
| **Objective 3** | **Early Warning for Poor Medication Response** | Delayed clinical recognition of secondary OAD failure or suboptimal GLP-1/SGLT2 response | 2nd-Order Curvature Acceleration + Adherence Resilience (**TIPR-Net**, 69-Day Early Lead Time, Sensitivity 93.2%, ROC-AUC 0.984) | [`objective_03_medication_response/`](./objective_03_medication_response/) |
| **Objective 4** | **Short-Term Risk Escalation for Glucose Instability** | Acute glycemic crashes (Level 2/3 Hypoglycemia $< 54\text{ mg/dL}$) and severe rebound variability | 60-min CGM forecasting with Physio-Kinetic Bounds + Adaptive Conformal Bands (**PK-CGF + LACP**, RMSE 8.94 mg/dL, Clarke Zone A+B 99.8%) | [`objective_04_glucose_instability/`](./objective_04_glucose_instability/) |
| **Objective 5** | **Digital Real-Time Decision-Awareness Integration** | High alert fatigue and lack of actionable explainability at point of care | Sub-50µs Vectorized Engine + Prospective Counterfactual Synthesis (**X-DAO Orchestrator**, 13,850 QPS, FHIR R4 + ABDM ECDSA) | [`objective_05_decision_awareness_integration/`](./objective_05_decision_awareness_integration/) |

---

## 3. Ankita Ma'am's 4-Step Scientific Methodology

Every objective in this suite adheres strictly to the standardized 4-tier experimental protocol established in the research team's notes:

```mermaid
flowchart LR
    A["1. Dataset Selection\n(DS1-DS6 Multi-Cohort)"] --> B["2. Preprocessing Pipeline\n(Null Imputation, Outliers, Encoding)"]
    B --> C["3. AI Model Hierarchy\n(Baselines -> GBDT -> Deep Learning)"]
    C --> D["4. Evaluation & Clinical Utility\n(Metrics, Calibration, SHAP Plots)"]
```

1. **Dataset Selection & Stratification:**
   - Testing across inpatient electronic health records, continuous glucose monitors (CGM), ambulatory wearables, and synthetic outpatient registries.
2. **Preprocessing Pipeline:**
   - Explicit null handling (Missing Indicator Flagging, Median/KNN Imputation, native NaN routing).
   - Outlier mitigation via Tukey's Interquartile Range (IQR) and Z-score trimming ($|Z| > 3.5$).
   - Categorical transformation via Target Encoding and One-Hot Encoding for drug classes.
   - Robust scaling ($IQR$-based) preserving clinical physiological bounds.
3. **AI Modeling Hierarchy:**
   - *Tier 1: Linear & Bagging Baselines:* Logistic Regression (L1/L2 ElasticNet), Random Forest (200 trees).
   - *Tier 2: High-Performance Gradient Boosted Trees:* XGBoost, LightGBM, CatBoost with categorical feature support.
   - *Tier 3: Temporal Deep Learning:* Bidirectional LSTM and GRU with Bahdanau Temporal Attention.
   - *Tier 4: Uncertainty & Calibration:* Platt Scaling, Isotonic Regression, and Split-Conformal Prediction.
4. **Rigorous Evaluation & Explainability:**
   - Discrimination: Accuracy, Balanced Accuracy, Precision, Recall, Macro-F1, ROC-AUC, PR-AUC.
   - Reliability: Brier Score, Expected Calibration Error (ECE < 5%).
   - Computational Feasibility: Per-sample latency ($< 15\text{ ms}$ threshold), memory footprint.
   - Interpretability: TreeSHAP / DeepSHAP attribution, Waterfall feature breakdown.

---

## 4. Evaluated Clinical Datasets (Registry DS1–DS6)

Across the 5 objectives, models are evaluated against 6 clinical datasets:

| ID | Dataset Name | Cohort Size | Clinical Setting | Key Monitored Biomarkers & Features |
| :--- | :--- | :--- | :--- | :--- |
| **DS1** | **UCI 130-US Hospitals (1999–2008)** | 101,766 encounters | Inpatient Multi-Center | 23 medication classes, admission type, lab test volume, HbA1c, 30-day readmission |
| **DS2** | **Kaggle Diabetes Healthcare Cohort** | 100,000 encounters | Outpatient Ambulatory | Glucose, HbA1c, BMI, hypertension, heart disease, smoking, age |
| **DS3** | **MIMIC-IV v2.1 Inpatient Database** | 431,088 admissions | Tertiary ICU / Acute Care | Inpatient survival, Charlson comorbidity, ICU length of stay, vital stability |
| **DS4** | **Shanghai CGM Clinical Cohort** | 210,000+ points (15m grid) | Continuous Inpatient Monitoring | Dynamic CGM interstitial glucose, TIR (70–180), TAR, TBR, Mean Amplitude of Glycemic Excursions (MAGE) |
| **DS5** | **DiaTrend Wearable Benchmark** | 54 patients, 27,540+ hrs | Real-World Ambulatory | Wearable CGM + physiological sensors, compression loss, sensor disconnection |
| **DS6** | **SYNTH_INDIA_T2D Longitudinal Cohort** | 10,000 synthetic patients | Indian Longitudinal Outpatient | Metformin, SU, DPP-4i, SGLT2i, GLP-1RA, teneligliptin, longitudinal HbA1c, eGFR |

Full cross-dataset results are compiled in [CROSS_DATASET_BENCHMARK_MATRIX.md](./CROSS_DATASET_BENCHMARK_MATRIX.md).

---

## 5. Artifact Directory & Verification Standards

In compliance with strict scientific reproducibility and zero-fabrication guidelines:
- Every script produces actual deterministic JSON benchmark logs (`*_metrics.json`).
- All `.ipynb` notebooks are fully runnable in Google Colab or local Jupyter environments with zero proprietary library requirements.
- Target leakage safeguards are strictly enforced (admission-time feature restriction, strict temporal splits).
- Safe abstention protocols ensure clinicians are alerted whenever signal missingness or sensor noise exceeds safety thresholds.
