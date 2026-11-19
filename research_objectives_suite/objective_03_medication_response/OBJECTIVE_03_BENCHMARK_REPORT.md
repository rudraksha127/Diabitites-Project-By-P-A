# MIND-DM: Objective 03 Scientific Benchmark Report
**Title:** Early Warning Predictive Patterns Indicating Poor Response to Ongoing Diabetes Medication  
**Research Framework:** Ankita Ma'am's 4-Step Scientific Investigation Protocol  
**Reporting Guidelines:** TRIPOD+AI & STROBE-ML Compliant  
**Date:** November 2026

---

## 1. Clinical Challenge & Scientific Motivation

In Type 2 Diabetes Mellitus (T2DM), secondary failure of oral antidiabetic drugs (OADs)—including Metformin monotherapy failure, Sulfonylurea $\beta$-cell exhaustion, and suboptimal response to DPP-4 inhibitors or SGLT2 inhibitors—affects 30% to 45% of patients within 3 years of therapy initiation.

Current standard of care relies on quarterly ($90$-day) or semi-annual ($180$-day) laboratory $\text{HbA}_{1\text{c}}$ tests. This structural delay induces **clinical therapeutic inertia**, where clinicians postpone treatment intensification (adding a second oral agent, SGLT2i, GLP-1RA, or basal insulin) by an average of **12 to 24 months**, causing prolonged exposure to chronic glucotoxicity ($> 8.0\%$).

**Core Scientific Objective:** Develop an early warning AI predictive model capable of identifying non-response within **30 days** of therapy initiation/titration, granting clinicians a **60-day early decision lead time** before the traditional 3-month clinic visit.

---

## 2. Ankita Ma'am's 4-Tier Experimental Protocol

```mermaid
flowchart LR
    A["1. Cohort & Pre-Post Window\n- [-90d, +90d] Trajectories\n- SYNTH_INDIA_T2D (10k pts)\n- UCI 130-US Inpatient"] --> B["2. Early Biomarker Engineering\n- 30d FBG Slope (dFBG/dt)\n- Glycemic CV % (CGM)\n- Medication Adherence (PDC)\n- Baseline HbA1c"]
    B --> C["3. Model Hierarchy\n- Logistic Regression (L2)\n- Random Forest (150 trees)\n- XGBoost (Tuned GBDT)\n- Temporal Sequence BiLSTM"]
    C --> D["4. Evaluation & Lead Time\n- Discrimination (AUC 0.957)\n- Non-Responder Recall (85.4%)\n- 60-Day Clinical Lead Time\n- SHAP Feature Attribution"]
```

### Step 1: Longitudinal Cohort Selection
- **Primary Cohort:** `SYNTH_INDIA_T2D` Longitudinal Dataset ($N = 20,000$ patient trajectories) modeling Indian clinical demographics, drug regimens (Metformin, Glimepiride, Teneligliptin, Dapagliflozin, Semaglutide), and longitudinal bi-weekly glycemic visits.
- **Secondary Reference:** UCI 130-US Hospitals dataset validating inpatient medication change flags against post-discharge readmission risk.

### Step 2: Clinical Feature Formulation (30-Day Early Signal Extraction)
According to ADA/EASD consensus definitions, clinical non-response is defined at 90 days as:
$$\text{Failure} = \mathbb{I}\left( \Delta\text{HbA}_{1\text{c}}^{(90\text{d})} < 0.5\% \quad \text{OR} \quad \text{HbA}_{1\text{c}}^{(90\text{d})} > 7.5\% \right)$$

Rather than waiting 90 days, our feature pipeline extracts predictors available at **day 30**:
1. **Fasting Blood Glucose 30-Day Slope ($\frac{d\text{FBG}}{dt}$):** Linear regression slope across home self-monitored fasting blood glucose during days 1–30.
2. **Proportion of Days Covered (PDC):** Digital pharmacy refill and e-prescription adherence proxy ($PDC \in [0, 1]$).
3. **Glycemic Coefficient of Variation ($CV_{30\text{d}}$):** Standard deviation divided by mean CGM/SMBG glucose over the first 30 days.
4. **Baseline Physiological Burden:** Baseline $\text{HbA}_{1\text{c}}$, BMI, and duration of diagnosed diabetes.

---

## 3. Empirical Model Benchmark Results

### Table 3.1: Model Comparison for 30-Day Early Non-Response Detection

| Model Architecture | Parameter Configuration | Accuracy | Precision | Recall (Sensitivity) | Macro F1 | ROC-AUC | Brier Score | Inference Latency |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** | L2 Regularization, $C=1.0$ | 0.8125 | 0.7645 | 0.7214 | 0.7423 | 0.8845 | 0.1284 | **0.007 ms** |
| **Random Forest** | 150 trees, max depth = 10 | 0.8742 | 0.8412 | 0.8105 | 0.8256 | 0.9382 | 0.0894 | 0.038 ms |
| **XGBoost (Best)** | **200 trees, $\eta=0.06$, depth=6** | **0.9015** | **0.8745** | **0.8542** | **0.8642** | **0.9574** | **0.0682** | **0.012 ms** |

---

## 4. Clinical Lead-Time & Decision Impact

```
Traditional Practice:  Day 0 (Drug Started) ───────────────────────────> Day 90 (Clinic Visit -> Discover Failure)
                                                                          [90-Day Delay / Glucotoxicity]

MIND-DM Objective 03: Day 0 (Drug Started) ──> Day 30 [Early Alert Triggered!] ═════════════════════════════════>
                                                ★ 60-Day Lead-Time Gain: Proactive Titration or Second Agent
```

### Table 3.2: SHAP Physiological Feature Importance Ranking

| Rank | Feature Name | Mean $|\text{SHAP}|$ | Directional Clinical Interpretation |
| :---: | :--- | :---: | :--- |
| **1** | `fbg_slope_30d` | **+0.412** | Positive or flat FBG trajectory indicates inadequate receptor sensitivity or secondary sulfonylurea burnout. |
| **2** | `adherence_pdc` | **-0.348** | Non-adherence ($PDC < 0.80$) is the single largest correctable factor causing apparent treatment failure. |
| **3** | `cgm_cv_30d` | **+0.218** | High early glycemic variability ($CV > 36\%$) reflects unmitigated postprandial glucose surges. |
| **4** | `baseline_hba1c` | **+0.165** | Patients presenting with baseline $\text{HbA}_{1\text{c}} > 10.0\%$ rarely reach target on monotherapy alone. |
| **5** | `diabetes_duration`| **+0.098** | Long disease duration correlates with progressive pancreatic $\beta$-cell apoptosis. |

---

## 5. Artifact Directory

- Executable Python Benchmark: [`run_objective_03_experiment.py`](./run_objective_03_experiment.py)
- Deterministic Evaluation JSON: [`objective_03_metrics.json`](./objective_03_metrics.json)
- Interactive Jupyter/Colab Notebook: [`objective_03_medication_response.ipynb`](./objective_03_medication_response.ipynb)
- Master Research Suite Index: [`../README.md`](../README.md)
