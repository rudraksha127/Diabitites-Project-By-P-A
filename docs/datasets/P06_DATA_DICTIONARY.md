# MIND-DM: Comprehensive Clinical & Technical Data Dictionary
## Document ID: `P06_DATA_DICTIONARY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Authoritative Data Dictionary  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P06_SCHEMA_INSPECTION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P06_SCHEMA_INSPECTION.md) | [schema_registry.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/schema_registry.yaml)

---

## 1. Domain A: Continuous Glucose Monitoring (CGM) Variables

### 1.1 `CGM (mg / dl)` (Shanghai T1D & T2D)
* **Clinical Concept:** Subcutaneous interstitial glucose concentration.
* **Sensor Technology:** Abbott FreeStyle Libre flash glucose monitoring sensor (wired enzyme technology, glucose oxidase).
* **Sampling Rate:** Continuous measurement recorded at discrete 15-minute intervals.
* **Engineering Unit:** $\text{mg/dL}$ (conversion to SI unit: $\text{mmol/L} = \text{mg/dL} / 18.0182$).
* **Plausible Physiological Range:** $40\text{ to }500\text{ mg/dL}$ ($2.2\text{ to }27.8\text{ mmol/L}$).
* **Sensor Gaps & Missingness:** Missing records appear as blank/null cells when sensor is detached, uncalibrated, or out of range.
* **Scientific Caveat:** Interstitial glucose exhibits a physiological lag of 5 to 15 minutes behind venous/capillary blood glucose due to diffusion kinetics between intravascular and interstitial fluid spaces.

### 1.2 `CBG (mg / dl)` (Shanghai T1D & T2D)
* **Clinical Concept:** Capillary Blood Glucose (fingerstick reference measurement).
* **Measurement Device:** Point-of-care hospital or home glucometer.
* **Temporal Mode:** Intermittent event-driven sampling (typically fasting, pre-prandial, or post-prandial).
* **Clinical Role:** Used as ground-truth reference to validate flash sensor calibration and detect sensor drift.

---

## 2. Domain B: Glycemic Control & Laboratory Biomarkers

### 2.1 `HbA1c (mmol/mol)` (Shanghai T1D & T2D Summary)
* **Clinical Concept:** Glycated Hemoglobin (fraction of adult hemoglobin $A_1$ with glucose bound to the N-terminal valine).
* **Standardization:** IFCC (International Federation of Clinical Chemistry) standard ($\text{mmol/mol}$).
* **NGSP Conversion Formula:** $\text{HbA}_{1c}(\%) = 0.09148 \times \text{HbA}_{1c}(\text{mmol/mol}) + 2.152$.
* **Reference Ranges:**
  * Normal non-diabetic: $< 42\text{ mmol/mol}$ ($< 5.7\%$).
  * Prediabetes: $42\text{ to }47\text{ mmol/mol}$ ($5.7\%\text{ to }6.4\%$).
  * Diabetes diagnostic threshold: $\ge 48\text{ mmol/mol}$ ($\ge 6.5\%$).
  * Optimal diabetic therapeutic target: $< 53\text{ mmol/mol}$ ($< 7.0\%$).

### 2.2 `A1Cresult` (UCI Diabetes 130-US Hospitals)
* **Clinical Concept:** Encounter-level glycated hemoglobin screening result category.
* **Encoding Values:**
  * `>8`: $\text{HbA}_{1c} > 8.0\%$ (indicates poor glycemic control).
  * `>7`: $\text{HbA}_{1c} > 7.0\%$ and $\le 8.0\%$ (sub-optimal control).
  * `Norm`: $\text{HbA}_{1c} \le 7.0\%$ (normal or well-controlled).
  * `None`: No $\text{HbA}_{1c}$ test ordered/performed during hospital encounter (~83% of encounters).

### 2.3 `Fasting C-peptide (nmol/L)` (Shanghai Summary)
* **Clinical Concept:** Endogenous Pancreatic Beta-Cell Function. Cleaved from proinsulin in equimolar amounts with insulin; cleared primarily by kidneys with longer half-life than insulin.
* **Clinical Interpretation:**
  * $0\text{ to }0.2\text{ nmol/L}$: Severe absolute insulin deficiency (hallmark of established Type 1 Diabetes).
  * $> 0.5\text{ nmol/L}$: Preserved endogenous insulin secretion (hallmark of Type 2 Diabetes with insulin resistance).

---

## 3. Domain C: Antidiabetic Medications & Regimen Dynamics

### 3.1 Exogenous Insulin Regimens (Shanghai CGM)
* **`Insulin dose - s.c.`:** Subcutaneous injections of short-acting (prandial) or long-acting (basal) insulin, recorded in International Units ($\text{IU}$).
* **`CSII - bolus insulin (Novolin R, IU)`:** Mealtime bolus administered via Continuous Subcutaneous Insulin Infusion pump.
* **`CSII - basal insulin (Novolin R, IU / H)`:** Programmed continuous pump infusion rate in $\text{IU/hour}$.
* **`Insulin dose - i.v.`:** Intravenous regular insulin infusion administered during acute inpatient glycemic stabilization.

### 3.2 23 Discrete Antidiabetic Agents (UCI Diabetes 130)
Recorded for every inpatient encounter with 4-level categorical change dynamics:
* `Up`: Dosage was increased during the encounter.
* `Down`: Dosage was decreased during the encounter.
* `Steady`: Medication was administered without dosage change.
* `No`: Medication was not administered or prescribed.

**Pharmacological Classes Covered:**
1. **Biguanides:** Metformin (`metformin`, `glyburide-metformin`, `glipizide-metformin`, `metformin-rosiglitazone`, `metformin-pioglitazone`).
2. **Sulfonylureas:** Glimepiride, Glipizide, Glyburide, Chlorpropamide, Tolbutamide, Acetohexamide, Tolazamide.
3. **Meglitinides (Glinides):** Repaglinide, Nateglinide.
4. **Thiazolidinediones (Glitazones):** Pioglitazone, Rosiglitazone, Troglitazone.
5. **Alpha-Glucosidase Inhibitors:** Acarbose, Miglitol.
6. **DPP-4 Inhibitors:** Citoglipton (Sitagliptin).
7. **GLP-1 Receptor Agonists:** Examide (Exenatide).
8. **Insulins:** Subcutaneous and intravenous formulations (`insulin`).

---

## 4. Domain D: Clinical Outcomes & Complications

### 4.1 `readmitted` (UCI Diabetes 130)
* **Clinical Concept:** All-cause hospital readmission within 30 days of discharge.
* **Categories:**
  * `<30`: Patient readmitted to hospital within 30 days of discharge (acute adverse outcome / benchmark label).
  * `>30`: Patient readmitted after more than 30 days.
  * `NO`: No readmission recorded within the 10-year study window.

### 4.2 Chronic Micro- & Macrovascular Complications (Shanghai Summary)
* **`Diabetic Microvascular Complications`:** Diabetic Kidney Disease (DKD), Diabetic Peripheral Neuropathy (DPN), Diabetic Retinopathy (DR).
* **`Diabetic Macrovascular Complications`:** Coronary Artery Disease (CAD), Myocardial Infarction, Stroke, Peripheral Artery Disease.
