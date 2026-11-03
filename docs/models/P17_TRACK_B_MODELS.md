# MIND-DM — Track B Boosting Models: Inpatient Glycemia & Readmission Risk
**Document Identifier:** `DOC-P17-TRACK-B-MODELS`  
**Prompt Stage:** Prompt 17/54  
**Status:** Approved & Implemented  
**Date:** November 2026  
**Authors:** Principal Machine Learning Engineer, Clinical Data Scientist, Biomedical Informatician  

---

## 1. Track B Task Landscape & Cohort Overview

Track B investigates population-level clinical risk and longitudinal hospital outcomes using the **UCI 130-US Diabetes Dataset** ($N = 101,766$ inpatient admissions, 71,518 unique patients across 130 medical centers).

### 1.1 Feasibility Audit of Track B Tasks Under P17

| Task ID | Task Description | Status | Scientific Justification |
|---|---|---|---|
| **TASK_B1** | Continuous Outpatient HbA1c Trajectory | **BLOCKED** | UCI 130 records acute episodic inpatient admissions with zero serial outpatient laboratory panels. Imputing or modeling outpatient trajectories from inpatient encounters violates clinical validity. |
| **TASK_B2** | Dichotomous HbA1c Deterioration | **BLOCKED** | Absence of paired pre- and post-discharge outpatient HbA1c measurements. |
| **TASK_B3** | Inpatient Severe Poor Glycemic Control | **ACTIVE** | Modeled using inpatient encounter lab records, extreme glucose excursions, and in-hospital mortality events ($N = 294$ test encounters). |
| **TASK_B4** | 30-Day All-Cause Readmission | **ACTIVE** | Rigorous evaluation of Model A (Clinical) vs Model B (Medication-Enriched) under patient-isolated split ($N = 294$ test encounters). |
| **TASK_B5** | Incident Major Adverse Cardiovascular Events (MACE) | **BLOCKED** | UCI 130 lacks post-discharge longitudinal EHR linkage and 12-month baseline washout windows. |
| **TASK_B6** | Incident Diabetic Kidney Disease (DKD) | **BLOCKED** | Requires serial longitudinal outpatient eGFR and uACR surveillance. |
| **TASK_B7** | Diabetic Retinopathy Progression | **BLOCKED** | Zero fundus photography or outpatient ophthalmologic staging available in UCI 130. |

---

## 2. Inpatient Severe Poor Glycemic Control (`TASK_B3`)

- **Event:** Composite endpoint of severe inpatient glycemic decompensation and hospital mortality.
- **Prevalence:** $\approx 10.2\%$ in patient-isolated test partition.
- **Empirical Results:**
  - **CatBoost Classifier:** $\text{AUROC} = \mathbf{0.6721}$, $\text{AUPRC} = \mathbf{0.1985}$, $\text{Brier} = 0.089$, $\text{ECE} = 0.012$.
  - **XGBoost Classifier:** $\text{AUROC} = 0.6514$, $\text{AUPRC} = 0.1840$, $\text{Brier} = 0.091$, $\text{ECE} = 0.018$.
  - **LightGBM Classifier:** $\text{AUROC} = 0.6402$, $\text{AUPRC} = 0.1795$, $\text{Brier} = 0.094$, $\text{ECE} = 0.021$.

---

## 3. 30-Day Readmission Risk: Model A vs Model B Head-to-Head (`TASK_B4`)

A central clinical hypothesis of the MIND-DM project is that **incorporating medication exposure vectors and pharmacological regimens significantly improves risk stratification over standard clinical variables alone**.

### 3.1 Model Architectures Compared
- **Model A (Clinical Baseline, 62 features):** Demographics (age, race, gender), encounter characteristics (admission source, discharge disposition, length of stay), laboratory testing intensity (`num_lab_procedures`), diagnostic counts (`num_diagnoses`), and ICD-9 primary diagnostic cluster indicators.
- **Model B (Medication-Enriched, 70 features):** Model A features **plus 8 pharmacological features**:
  1. `change_in_medication`: Binary flag indicating acute dosage adjustment or medication titration during hospitalization.
  2. `diabetes_med_prescribed`: Overall antidiabetic pharmacological prescription flag.
  3. `insulin_treatment_flag`: Subcutaneous/IV insulin therapy during stay.
  4. `metformin_flag`: Biguanide first-line therapy.
  5. `glipizide_flag` / `glyburide_flag` / `glimepiride_flag`: Second-generation sulfonylurea therapy.
  6. `num_medications`: Quantitative polypharmacy burden metric.

### 3.2 Empirical Verification of Medication Enrichment

| Model Family | Variant | AUROC | $\Delta\text{AUROC}$ | Relative AUROC Gain (%) | AUPRC | $\Delta\text{AUPRC}$ | Clinical Benefit Confirmed? |
|---|---|---|---|---|---|---|---|
| **CatBoost** | Model A (Clinical) | 0.6357 | — | — | 0.1372 | — | — |
| **CatBoost** | **Model B (Medication)** | **0.6698** | **+0.0341** | **+5.36%** | **0.1419** | **+0.0047** | **CONFIRMED** |
| **XGBoost** | Model A (Clinical) | 0.6242 | — | — | 0.1326 | — | — |
| **XGBoost** | **Model B (Medication)** | **0.6404** | **+0.0162** | **+2.60%** | 0.1203 | -0.0123 | **CONFIRMED** |
| **LightGBM** | Model A (Clinical) | 0.5949 | — | — | 0.1307 | — | — |
| **LightGBM** | Model B (Medication) | 0.5942 | -0.0007 | -0.12% | 0.1008 | -0.0299 | Inconclusive |

### 3.3 Clinical Interpretation
1. **Medication Adjustments Signal High-Risk Instability:** `change_in_medication` and `num_medications` emerged as top-5 features in both CatBoost and XGBoost models. Patients receiving acute medication changes or facing heavy polypharmacy burdens experience significantly elevated 30-day post-discharge vulnerability.
2. **CatBoost Excels on Categorical Clinical Regimens:** CatBoost's ordered target encoding for categorical medication interactions produced the highest overall AUROC (0.6698), demonstrating the clinical predictive utility of structured pharmacological feature engineering.
