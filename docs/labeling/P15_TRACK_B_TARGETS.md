# MIND-DM — Prompt 15: Track B (Longitudinal Inpatient) Prediction Targets Specification

## 1. Overview & Cohort Context

**Track B** addresses risk intelligence across acute inpatient hospitalization encounters derived from:
- **UCI 130-US Hospitals (1999–2008)**: 101,766 encounters across 71,518 unique diabetic patients.

All prediction indices $t_0$ represent either:
1. **Admission Timestamp**: For in-hospital glycemic decompensation modeling (Task B3).
2. **Discharge Timestamp**: For post-discharge 30-day readmission modeling (Task B4).

---

## 2. Target Specifications by Task

### 2.1 Task B3: Inpatient Severe Poor Glycemic Control (`ACTIVE`)
- **Clinical Objective**: Identify patients admitted with acute glycemic dysregulation requiring immediate insulin titration or endocrine consultation.
- **Prediction Index ($t_0$)**: Hospital admission.
- **Forecast Horizon**: Full length of inpatient stay ($1 \le \text{LOS} \le 14$ days).
- **Target Formulation**:
  $$Y_{\text{glyc}} = \mathbb{I}\Big(\text{max\_glu\_serum} \in \{">300"\} \;\vee\; \text{a1c\_result} \in \{">8"\}\Big)$$
- **Clinical Reference**: ADA Standards of Care (2026), Section 16: *Diabetes Care in the Hospital*.

### 2.2 Task B4: Medication-Aware 30-Day Readmission Risk (`ACTIVE`)
- **Clinical Objective**: Predict unplanned 30-day all-cause hospital readmission, evaluating whether inpatient medication management data provides incremental predictive signal.
- **Prediction Index ($t_0$)**: Hospital discharge.
- **Forecast Horizon**: 30 days post-discharge.
- **Target Formulation**:
  $$Y_{\text{readmit}} = \begin{cases} 1 & \text{if readmitted within } \le 30 \text{ days} \\ 0 & \text{if not readmitted within } 30 \text{ days} \\ \text{NaN (Censored)} & \text{if patient died in hospital or entered hospice} \end{cases}$$
- **Comparative Modeling Architecture**:
  - **Model A (Baseline Clinical)**: Demographics (`age`, `race`, `gender`), admission source, prior utilization (`number_inpatient`, `number_emergency`, `number_outpatient`), number of diagnoses, baseline length of stay.
  - **Model B (Medication-Aware)**: Model A covariates + inpatient pharmacotherapy features (`insulin`, 23 oral antidiabetic agents, `change` in medications, `diabetesMed`).
- **Hypothesis**: Model B achieves a statistically significant improvement in discriminative performance ($\Delta \text{AUROC} > 0, \Delta \text{AUPRC} > 0$) over Model A.
- **Mandatory Invariants**: Zero causal claims; prescription $\ne$ ingestion; treatment escalation $\ne$ deterioration.

### 2.3 Task B1: Future Continuous HbA1c Regression (`BLOCKED`)
- **Target**: Continuous HbA1c value at 3, 6, and 12 months post-discharge.
- **Status**: **`BLOCKED`**. UCI 130 is an acute inpatient dataset that lacks longitudinal outpatient clinic linkages and serial quarterly laboratory HbA1c measurements.

### 2.4 Tasks B5, B6, B7: Incident Complication Outcomes (`BLOCKED`)
- **Targets**: Incident MACE (B5), Incident Diabetic Kidney Disease (B6), Incident Diabetic Retinopathy (B7).
- **Status**: **`BLOCKED`**. Episodic hospital billing data cannot reliably verify a disease-free baseline or track outpatient outcomes without comprehensive longitudinal registry linkages.

---

## 3. Empirical Class Distributions & Prevalence (UCI 130 Sample Run)

Derived from [`data/model_ready/labels_manifest.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities by Ankita Ma'am/data/model_ready/labels_manifest.json):

| Split | Total Encounters | Unique Patients | 30-Day Readmission Positives (%) | Severe Glycemic Event Positives (%) | Censored / Hospice Encounters |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 1,424 | 1,240 | 142 (10.14%) | 134 (9.41%) | 23 (1.61%) |
| **Validation** | 302 | 280 | 32 (10.60%) | 29 (9.60%) | 5 (1.65%) |
| **Test** | 274 | 262 | 28 (10.22%) | 26 (9.49%) | 4 (1.46%) |
