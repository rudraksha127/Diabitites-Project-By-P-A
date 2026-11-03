# MIND-DM — Prompt 16: Track B Type 2 Diabetes Baselines & Feasibility Protocol

## 1. Clinical Context & Cohort Realities

Track B focuses on inpatient glycemic management and long-term Type 2 Diabetes complications. The frozen model-ready cohort is derived from the **UCI 130 Inpatient Diabetes Dataset** ($N = 101,766$ historical hospital encounters across 130 US hospitals, 1999–2008).

### Methodological Cohort Boundaries
1. **Acute Inpatient Scope**: The UCI 130 dataset consists exclusively of acute episodic hospital admissions (LOS 1–14 days).
2. **Missing Longitudinal Outpatient Panels**: Encounters contain admission laboratory tests and medication dispensations, but lack serial outpatient HbA1c monitoring at 3, 6, or 12 months.
3. **Competing Risks**: In-hospital mortality ($n=1,652$) and transfers to hospice/palliative care ($n=632$) preclude 30-day readmission and must be treated as competing censoring events rather than standard negative controls.

---

## 2. Inpatient Severe Poor Glycemic Control (`TASK_B3`)

### 2.1 Outcome Definition
Defined as severe hyperglycemia during hospitalization:
- Peak serum glucose $> 300\text{ mg/dL}$ or entry $\text{HbA1c} > 8.0\%$ ($64\text{ mmol/mol}$).
- **Prevalence**: $\approx 9.5\%$ across train, validation, and test splits.

### 2.2 Baseline Models Evaluated
1. **Rule-Based Heuristic**: Identifies high risk if inpatient laboratory procedure volume $> 50$.
2. **Standard Logistic Regression**: Binomial logistic model fitted on all 70 admission covariates.
3. **L1 Regularized Logistic (Sparse Lasso)**: Feature-selection model penalizing non-predictive clinical noise ($\lambda = 0.5$).
4. **Class-Weighted Logistic**: Balanced inverse-prevalence weighting addressing the 9:1 negative-to-positive ratio.

---

## 3. Medication-Aware 30-Day Readmission Risk (`TASK_B4`)

### 3.1 Dual-Model Architectural Benchmark
To evaluate the specific prognostic contribution of medication regimens, Prompt 16 establishes a rigorous comparative framework:

```
+----------------------------------------------------------------------------------------------------+
|                                    TRACK B READMISSION BENCHMARK                                   |
+----------------------------------------------------------------------------------------------------+
|  MODEL A: CLINICAL BASELINE (d = 62)                  MODEL B: MEDICATION-ENRICHED (d = 70)        |
|  - Patient Demographics (Age, Race, Gender)           - All 62 Clinical Baseline Covariates        |
|  - Encounter Dynamics (Admission Type, Source, LOS)   - 23 Antidiabetic Medication Regimens        |
|  - Hospital Utilization (Inpatient, ER, Outpatient)   - Medication Modification Flag (change: Ch)  |
|  - Diagnostic Complexity (Number of Diagnoses)        - Diabetes Medication Prescribed Flag        |
|  - Laboratory Volumes (Number of Lab Procedures)      - Insulin Administration Indicator           |
+----------------------------------------------------------------------------------------------------+
```

### 3.2 Competing Risk & Censoring Protocol
Patients who expired during hospitalization or were discharged to hospice care ($n=2,284$ total) are excluded from the binary readmission denominator (`is_eligible = False`), preventing fatal outcome misclassification.

---

## 4. Continuous Outpatient HbA1c Regression (`TASK_B1`) — Feasibility Audit

### 4.1 Formal Scientific Audit
- **Requirement**: Prospective continuous prediction of $\text{HbA1c}(t_0 + 3\text{m}, 6\text{m}, 12\text{m})$.
- **Data Reality**: Only $18.1\%$ of UCI 130 admissions have an entry HbA1c recorded ($81.9\%$ unmeasured). Furthermore, follow-up encounters in the dataset represent unscheduled acute hospitalizations rather than scheduled routine outpatient HbA1c monitoring.
- **Scientific Feasibility Ruling**: **`BLOCKED`**
- **Rationale**: Imputing or synthesizing prospective continuous HbA1c across disconnected hospital encounters would fabricate artificial outcomes and violate GRAVITAS reliability invariants.
- **Verification**: The four candidate linear algorithms (Linear Regression, Ridge, Lasso, ElasticNet) were implemented and verified on a controlled synthetic clinical cohort (`tests/baselines/test_regression_baselines.py`), and will remain frozen until an outpatient longitudinal cohort is ingested.
