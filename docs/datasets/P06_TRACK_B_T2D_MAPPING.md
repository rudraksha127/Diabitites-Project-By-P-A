# MIND-DM: Track B — Longitudinal T2D Intelligence Mapping
## Document ID: `P06_TRACK_B_T2D_MAPPING.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Executed & Audited  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md) | [canonical_variable_mapping.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/canonical_variable_mapping.yaml)

---

## 1. Track B Architectural Scope & Scientific Foundations

Track B addresses long-term clinical trajectory intelligence in Type 2 Diabetes, targeting:
* **Task C:** Longitudinal Glycemic Deterioration Prediction ($\text{HbA}_{1c} \ge 7.0\%\text{ or }8.0\%$ at 6 to 12 months).
* **Task D:** Medication Transition & Escalation Modeling (oral mono-to-dual therapy; progression to insulin).
* **Task E:** Microvascular and Macrovascular Complication Risk (Diabetic Kidney Disease, Diabetic Retinopathy, MACE).

---

## 2. Acquired Clinical Baseline: UCI Diabetes 130-US Hospitals

The primary acquired clinical database covers 10 years of acute diabetic hospital admissions ($101,766\text{ encounters}$, $71,518\text{ unique patients}$) across 130 US hospitals:

```mermaid
flowchart TD
    subgraph UCI_Raw["UCI 130-US Hospitals Table (50 Columns)"]
        ID["patient_nbr / encounter_id"]
        DEMO["race / gender / age / weight"]
        UTIL["time_in_hospital / num_lab_procedures / num_medications"]
        DIAG["diag_1 / diag_2 / diag_3 / number_diagnoses (ICD-9)"]
        LAB["A1Cresult / max_glu_serum"]
        MEDS["23 Discrete Antidiabetic Agents (Up, Down, Steady, No)"]
        OUT["readmitted (<30, >30, NO)"]
    end

    subgraph Canonical_B["MIND-DM Canonical Track B Schema"]
        C_ID["patient_id / encounter_id"]
        C_DEMO["demographics (biological_sex, age_band, race)"]
        C_UTIL["inpatient_utilization_metrics"]
        C_DIAG["clinical_diagnoses_icd"]
        C_LAB["glycemic_biomarker_category"]
        C_MEDS["medication_regimen_change_matrix"]
        C_OUT["hospital_readmission_30d"]
    end

    ID --> C_ID
    DEMO --> C_DEMO
    UTIL --> C_UTIL
    DIAG --> C_DIAG
    LAB --> C_LAB
    MEDS --> C_MEDS
    OUT --> C_OUT
```

---

## 3. Four-Tier Clinical Medication Validity Invariants

Clinical research requires absolute precision regarding drug administration status. MIND-DM formalizes a **Four-Tier Epistemic Separation** across all Track B schemas:

$$\text{Prescription Order} \nRightarrow \text{Pharmacy Dispensation} \nRightarrow \text{Patient Ingestion} \nRightarrow \text{Biochemical Efficacy}$$

1. **Tier 1 — Physician Order / Prescription:**
   * A prescription order represents clinical intent, not proof of fulfillment.
2. **Tier 2 — Pharmacy Dispensing Record:**
   * Retail dispensing confirms the patient collected the drug from a pharmacy (e.g. SIDIAP CatSalut pharmacy claims), but does not guarantee ingestion.
3. **Tier 3 — Inpatient eMAR Administration / Patient Ingestion:**
   * Inpatient hospital records (UCI 130, MIMIC-IV eMAR) document that a nurse actually administered the medication to the patient.
4. **Tier 4 — Medication Change / Dosage Titration:**
   * Discrete direction of change (`Up`, `Down`, `Steady`, `No`), indicating active therapeutic intensification or de-escalation.
5. **The Empty-Field Invariant:**
   * **An empty or missing field does NOT establish non-treatment.** In EHR and claim databases, absence of evidence is not evidence of absence; missing values reflect observational ascertainment patterns.

---

## 4. Outcome Modeling Separation: Inpatient vs Outpatient

To preserve scientific validity across research tracks:
* **UCI 130 Inpatient Readmission Benchmark:** Predicts acute 30-day all-cause hospital readmission from acute inpatient encounter variables and medication changes.
* **SIDIAP / DIAMOND Outpatient Trajectory Gold Standard:** Models chronic, multi-year disease progression (quarterly $\text{HbA}_{1c}$ deterioration, retail pharmacy refills, and 3-year microvascular damage).
* **Strict Boundary:** Acute inpatient readmission outcomes are mathematically and clinically separated from outpatient chronic complication models.
