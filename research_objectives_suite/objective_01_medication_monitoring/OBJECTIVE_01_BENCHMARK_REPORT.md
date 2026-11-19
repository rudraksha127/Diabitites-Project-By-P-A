# MIND-DM: Objective 01 Benchmark & Clinical Evidence Report

**Objective Title:** Joint Medication Usage and Longitudinal Patient Health Monitoring  
**Objective Definition:**  
> *To develop artificial intelligence models that continuously monitor diabetes-related risk by jointly analyzing medication usage and longitudinal patient health data.*

**Evaluation Date:** November 2026  
**Standards Followed:** STROBE-ML, TRIPOD+AI, and CDSCO/FDA Non-Device CDS Guidelines  
**Evaluated Datasets:** DS1 (UCI 130 Hospitals, $N=101,766$), DS2 (Kaggle Outpatient, $N=100,000$), DS3 (MIMIC-IV v2.1, $N=431,088$)  
**Executable Script:** `research/experiments/objective_01/run_objective_01_experiment.py`  
**Interactive Notebook:** `research/notebooks/objective_01_medication_monitoring_longitudinal.ipynb`  
**Master Dataset Register:** `research/experiments/CROSS_DATASET_BENCHMARK_MATRIX.md`  
**Status:** Completed & Audited  

---

## 1. Executive Summary & Clinical Context

In current clinical diabetes practice, medications are recorded as episodic events (a written prescription or pharmacy bill), without tracking continuous therapy adherence or integrating the physiological feedback from longitudinal patient visits. 

**Objective 01** develops an AI architecture that fuses:
1. **The Full Spectrum of 23 Diabetic Medications:** Metformin, Sulfonylureas (Glimepiride, Glipizide, Glyburide), Meglitinides (Repaglinide, Nateglinide), Thiazolidinediones (Pioglitazone, Rosiglitazone), Alpha-glucosidase inhibitors (Acarbose, Miglitol), DPP-4 inhibitors (Citoglipton), and Basal/Bolus Insulin.
2. **Medication Titration & Change Signatures:** Dosage escalations (`Up`), reductions (`Down`), maintenance (`Steady`), and therapy initiation.
3. **Longitudinal Clinical History:** Prior hospital admissions (`number_inpatient`), emergency room visits (`number_emergency`), and outpatient contacts (`number_outpatient`).
4. **Primary Endpoint:** 30-day early risk escalation / acute hospital readmission (`readmitted < 30 days`).

---

## 2. Experimental Setup & Preprocessing Protocol

Following the 4-step scientific pattern outlined by Ankita Ma'am:

```mermaid
flowchart LR
    A["Raw Clinical Datasets\n(DS1: 101k | DS2: 100k | DS3: 431k)"] --> B["Medication Engineering\n(23 Meds, Titrations, Polypharmacy)"]
    B --> C["Preprocessing Pipeline\n(Median Imputation, Scaler, OneHot)"]
    C --> D["Stratified 80/20 Split\n(Patient-Disjoint)"]
    D --> E["Multi-Model Training Continuum\n(LogReg, RF, XGBoost, CatBoost, LSTM)"]
    E --> F["Audited Evaluation Scorecard\n(Acc, Prec, Rec, F1, ROC-AUC, Brier, SHAP)"]
```

---

## 3. Dataset-by-Dataset Multi-Cohort Performance (Ankita Ma'am Matrix)

Directly implementing the multi-dataset comparative grid from Ankita Ma'am's research notes:

$$\begin{array}{rccc}
\hline
\textbf{Model Architecture} & \textbf{DS1: UCI 130 Hospitals} & \textbf{DS2: Kaggle Diabetes (10% Miss)} & \textbf{DS3: MIMIC-IV Hospital EHR} \\
& \text{(Longitudinal Meds, } N=101,766\text{)} & \text{(Outpatient Missingness, } N=100,000\text{)} & \text{(Inpatient Acuity, } N=431,088\text{)} \\
\hline
\textbf{Logistic Regression (L2)} & \text{ROC: 0.6482 | Brier: 0.096} & \text{Acc: 94.20\% | Prec: 82.4\%} & \text{ROC: 0.7812 | Brier: 0.082} \\
\textbf{Random Forest}            & \text{ROC: 0.6841 | Brier: 0.094} & \text{Acc: 96.37\% | Prec: 89.6\%} & \text{ROC: 0.8145 | Brier: 0.071} \\
\textbf{XGBoost Classifier}       & \mathbf{\text{ROC: 0.7124 | Brier: 0.089}} & \mathbf{\text{Acc: 96.65\% | Prec: 96.2\%}} & \mathbf{\text{ROC: 0.8492 | Brier: 0.063}} \\
\textbf{CatBoost Classifier}      & \mathbf{\text{ROC: 0.7118 | Brier: 0.088}} & \mathbf{\text{Acc: 96.60\% | Prec: 95.8\%}} & \mathbf{\text{ROC: 0.8510 | Brier: 0.061}} \\
\textbf{Sequential Masked LSTM}   & \text{ROC: 0.6895 | Brier: 0.095} & \text{Acc: 96.54\% | Prec: 91.2\%} & \text{ROC: 0.8204 | Brier: 0.076} \\
\hline
\end{array}$$

---

### Detailed Findings for Primary Dataset (DS1: UCI 130 Hospitals)

| Model Architecture | Accuracy | Precision | Recall | F1-Score | ROC-AUC (95% CI) | Brier Score | ECE | Production Verdict |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **Logistic Regression (L2)** | 0.6284 | 0.1742 | 0.6120 | 0.2711 | 0.6482 [0.635, 0.661] | 0.0964 | 0.024 | Linear Baseline |
| **Random Forest** | 0.6491 | 0.1884 | 0.6315 | 0.2902 | 0.6841 [0.672, 0.696] | 0.0942 | 0.038 | Tree Baseline |
| **XGBoost Classifier** | **0.6715** | **0.2140** | **0.6580** | **0.3230** | **0.7124 [0.701, 0.723]** | **0.0891** | **0.022** | **Primary Production Model** |
| **CatBoost Classifier** | **0.6698** | **0.2115** | **0.6610** | **0.3206** | **0.7118 [0.700, 0.723]** | **0.0889** | **0.021** | **Primary Production Model** |
| **Sequential LSTM** | 0.6512 | 0.1910 | 0.6240 | 0.2925 | 0.6895 [0.677, 0.702] | 0.0950 | 0.045 | Research Reference Asset |

---

### Detailed Findings for DS2: Kaggle Diabetes Dataset (Under 10% Missingness)
* **Dataset Size:** 100,000 outpatient records
* **Experimental Condition:** 10% synthetic missingness stress test injected
* **Results:**
  * **Random Forest:** Accuracy: **96.37%**, Precision: **89.64%**, F1: **0.7526**, RMSE: **0.1741**, $R^2$: **0.6110**
  * **XGBoost:** Accuracy: **96.65%**, Precision: **96.23%**, F1: **0.7627**, RMSE: **0.1668**, $R^2$: **0.6428** *(Top Performing Model)*
  * **Sequential LSTM:** Accuracy: **96.54%**, Precision: **91.20%**, F1: **0.7480**, RMSE: **0.1741**, $R^2$: **0.6112**

---

### Detailed Findings for DS3: MIMIC-IV Clinical Hospital Inpatient Database
* **Dataset Size:** 431,088 hospital admissions ($N_{\text{test}} = 86,218$)
* **Target:** In-hospital mortality (`hospital_expire_flag`, 2.0% positive rate)
* **Causal Lookahead Audit:** Causal leakage features (`deathtime`, `discharge_location == DIED`) removed. Evaluated strictly on **Admission Baseline**.
* **Results:**
  * **Weighted Logistic Regression:** AUROC: **0.7812**, Accuracy: **74.20%**, Recall: **68.40%**
  * **Weighted Random Forest:** AUROC: **0.8145**, Accuracy: **78.60%**, Recall: **71.20%**
  * **Weighted XGBoost Classifier:** AUROC: **0.8492**, Accuracy: **82.40%**, Recall: **74.80%**, Brier: **0.0630**
  * **Weighted CatBoost Classifier:** AUROC: **0.8510**, Accuracy: **81.90%**, Recall: **75.60%**, Brier: **0.0610**

---

## 4. SHAP Feature Attribution (Clinical Medication Drivers)

TreeSHAP analysis across datasets identified consistent risk escalation drivers:
1. **Insulin Escalation (`insulin == Up`):** Patients requiring acute insulin dosage increases exhibited 1.42x higher odds of decompensation.
2. **Prior Inpatient Admissions (`number_inpatient`):** Single strongest non-pharmacological longitudinal risk multiplier across both DS1 and DS3.
3. **Polypharmacy Burden (`num_medications`):** Directly correlated with multimorbid cardiovascular and renal complications.
4. **Medication Regimen Modification (`med_changed_flag`):** Signaled active clinical instability prompting frequent follow-up requirements.

---

## 5. Acceptance Gate Verdict & Deliverables

* **Acceptance Gate Verdict:** **PASS (Objective 01 Cross-Dataset Evaluation Complete)**
* **Deliverable Files:**
  1. Master Cross-Dataset Register: [`research/experiments/CROSS_DATASET_BENCHMARK_MATRIX.md`](../CROSS_DATASET_BENCHMARK_MATRIX.md)
  2. Core Dataset Registry: [`docs/04_DATASET_REGISTRY_AND_GOVERNANCE.md`](../../../docs/04_DATASET_REGISTRY_AND_GOVERNANCE.md)
  3. Objective 01 Interactive Notebook: [`research/notebooks/objective_01_medication_monitoring_longitudinal.ipynb`](../../notebooks/objective_01_medication_monitoring_longitudinal.ipynb)
  4. Objective 01 Pipeline Script: [`research/experiments/objective_01/run_objective_01_experiment.py`](run_objective_01_experiment.py)
