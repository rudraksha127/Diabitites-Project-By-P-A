# MIND-DM — Prompt 15: Chronic Diabetic Complications Outcome Protocol & Feasibility

## 1. Clinical Context & Objective

Chronic diabetic complications account for the majority of morbidity, mortality, and healthcare expenditures in Type 2 Diabetes:
1. **Cardiovascular Disease (Task B5)**: Coronary artery disease, heart failure, and ischemic stroke.
2. **Diabetic Kidney Disease (Task B6)**: Progressive renal decline to end-stage renal disease (ESRD).
3. **Diabetic Retinopathy (Task B7)**: Microvascular retinal ischemia, neovascularization, and blindness.

This protocol establishes formal outcome definitions, clinical coding systems, and methodological criteria for prospective incident complication modeling.

---

## 2. Clinical Outcome Specifications & ICD-9 Codes

### 2.1 Major Adverse Cardiovascular Events (MACE) — Task B5
- **Outcome Definition**: First occurrence of acute myocardial infarction, acute ischemic or hemorrhagic stroke, hospital admission for congestive heart failure, or cardiovascular death.
- **Diagnostic Coding Criteria**:
  - *Acute Myocardial Infarction*: ICD-9 `410.x`
  - *Other Acute & Subacute Ischemic Heart Disease*: ICD-9 `411.x`, `412.x`, `414.x`
  - *Congestive Heart Failure*: ICD-9 `428.x`
  - *Cerebrovascular Disease / Stroke*: ICD-9 `430.x`, `431.x`, `433.x`, `434.x`, `436.x`
- **Clinical Reference**: 2026 ADA Standards of Care, Section 10: *Cardiovascular Disease and Risk Management*.

### 2.2 Diabetic Kidney Disease (DKD) — Task B6
- **Outcome Definition**: Incident renal impairment defined by persistent decline in estimated glomerular filtration rate ($\text{eGFR} < 60\,\text{mL/min/1.73m}^2$), persistent albuminuria ($\text{uACR} \ge 30\,\text{mg/g}$), or renal replacement therapy / kidney transplantation.
- **Diagnostic Coding Criteria**:
  - *Diabetes with Renal Manifestations*: ICD-9 `250.4x`
  - *Chronic Kidney Disease (Stages 1–5, ESRD)*: ICD-9 `585.x`
- **Clinical Reference**: 2026 ADA Standards of Care, Section 11: *Chronic Kidney Disease and Risk Management*.

### 2.3 Diabetic Retinopathy — Task B7
- **Outcome Definition**: First documented evidence of non-proliferative or proliferative diabetic retinopathy on dilated eye examination, optical coherence tomography (OCT), or digital fundus photography.
- **Diagnostic Coding Criteria**:
  - *Diabetes with Ophthalmic Manifestations*: ICD-9 `250.5x`
  - *Diabetic Retinopathy*: ICD-9 `362.01` (Background / NPDR), `362.02` (Proliferative / PDR)
- **Clinical Reference**: 2026 ADA Standards of Care, Section 12: *Retinopathy, Neuropathy, and Foot Care*.

---

## 3. Mandatory Methodological Requirements for Incident Modeling

To establish *incident* (new-onset) disease rather than detecting *prevalent* (pre-existing) chronic illness, an observational study must satisfy:

1. **Disease-Free Baseline Washout Period**: A minimum of **12 months of continuous pre-index medical records** confirming zero diagnostic codes, laboratory indications, or medication usage associated with the complication.
2. **Longitudinal Prospective Surveillance**: A minimum of **1 to 5 years of post-index follow-up** with routine screening compliance.
3. **Competing Risk Modeling**: Death from non-cardiovascular or non-renal causes must be modeled as a competing risk using cumulative incidence functions or Fine-Gray subdistribution hazards.

---

## 4. Feasibility Audit on Current MIND-DM Datasets

| Requirement | Available in UCI 130? | Feasibility Status |
| :--- | :--- | :--- |
| **Outpatient Linkage** | ❌ No (Hospital inpatient records only) | **`BLOCKED`** |
| **12-Month Baseline Washout** | ❌ No (Pre-admission outpatient records absent) | **`BLOCKED`** |
| **Serial Renal Labs (eGFR, uACR)** | ❌ No (Serum creatinine / urine albumin not recorded) | **`BLOCKED`** |
| **Retinal Fundus Photography** | ❌ No (Zero ophthalmology imaging data) | **`BLOCKED`** |
| **Multi-Year Outpatient Follow-up** | ❌ No (Only tracks 30-day readmissions) | **`BLOCKED`** |

### Scientific Conclusion:
Tasks B5, B6, and B7 are formally designated as **`BLOCKED`** for the current UCI 130 cohort. Fabricating proxy incident complication labels from acute discharge codes violates biostatistical standards and is strictly prohibited in MIND-DM. Future expansion to comprehensive longitudinal registries (e.g., CPRD, Optum EHR, VA Informatics) is required to activate these tasks.
