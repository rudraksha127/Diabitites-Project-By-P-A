# P11: Track B Implementation — EHR, Inpatient Encounters & Medication Dynamics

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 11/54 — Deep Missingness Analysis & Representation Engine  
> **Role:** Hospital EHR Data Architect & Clinical Informatics Engineer  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Track B addresses longitudinal electronic health records (EHR), multi-hospital inpatient care, medication regimen adjustments, and acute readmission risks. Unlike Track A's continuous sensor streams, Track B is inherently irregular, episodic, and dictated by provider ordering workflows.

This document details the Track B missingness implementation across the UCI 130 10-Year Diabetes Inpatient Dataset (`UCI_130_US_HOSPITALS`), structured for seamless compatibility with future cohorts (MIMIC-IV, SIDIAP, DIAMOND).

---

## 2. Inpatient Variable Missingness Profile

Analysis of all 101,766 hospital encounters generated the following empirical missingness profile:

| Variable Name | Variable Domain | Missing Rate | Informative Semantic Mapping | Downstream Clinical Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `max_glu_serum` | Clinical Chemistry | **94.75%** ($96,420 / 101,766$) | `NOT_MEASURED` | Serum laboratory glucose was not ordered; routine bedside fingersticks were used instead |
| `weight` | Anthropometry | **96.86%** ($98,569 / 101,766$) | `NOT_RECORDED` | Patient weight omitted from billing extract |
| `a1c_result` | Glycemic Biomarker | **83.28%** ($84,748 / 101,766$) | `NOT_MEASURED` | HbA1c not ordered during acute hospitalization |
| `medical_specialty` | Provider Specialty | **49.08%** ($49,949 / 101,766$) | `UNKNOWN` | Admitting physician specialty unmapped in administrative record |
| `payer_code` | Billing / Insurance | **39.56%** ($40,256 / 101,766$) | `UNKNOWN` | Commercial or unmapped payer |
| `race` | Demographic | **2.23%** ($2,273 / 101,766$) | `UNKNOWN` | Self-reported ethnicity unrecorded |

Visualized in **[Figure 1: Variable Missingness Rates](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/missingness/fig1_variable_missingness_rates.png)**.

---

## 3. Structural Missingness in Pharmacotherapy

In Track B, 23 specific antidiabetic medications were evaluated across all encounters, yielding **120,054 active medication events**:

```mermaid
flowchart TD
    EncounterRow[Inpatient Encounter Row] --> ScanDrugs[Scan 23 Antidiabetic Drug Fields]
    
    ScanDrugs --> DrugState{Documented Value}
    DrugState -->|No| Unprescribed[No Order Documented in Hospital Record]
    DrugState -->|Steady| Maintained[MAINTAINED_STEADY: Active Unchanged Regimen]
    DrugState -->|Up| Increased[DOSE_INCREASE: Inpatient Dose Titration Up]
    DrugState -->|Down| Decreased[DOSE_DECREASE: Inpatient Dose Titration Down]
    
    Unprescribed --> ClinicalRule1[RULE: Do NOT Assume Non-Adherence]
    Maintained --> CanonicalEvent[PrescriptionEvent / RegimenChangeEvent]
    Increased --> CanonicalEvent
    Decreased --> CanonicalEvent
```

### Critical Clinical Invariants Enforced:
1. **Absence of a Medication Record $\neq$ Non-Adherence**:
   When a drug field is marked `'No'`, it indicates that the hospital admitting team did not prescribe or document that specific agent during this acute stay. It **must not** be interpreted as proof that an ambulatory patient was non-adherent at home.
2. **Absence of a Diagnosis Code $\neq$ Absence of Disease**:
   Hospital discharge billing codes (ICD-9-CM) capture primary reasons for reimbursement. Chronic comorbidities (e.g. mild diabetic retinopathy) may be omitted if not actively treated during an acute myocardial infarction admission.
3. **Strict Non-Creation of False Continuous Histories**:
   The system treats hospital admissions as discrete, episodic point processes. We strictly avoid inventing daily outpatient blood glucose or medication histories between distant hospital admissions.

---

## 4. Multi-Variable Co-Missingness Dependencies

The pairwise correlation matrix ($\phi$) and Jaccard similarity matrix ($J$) reveal strong clinical ordering dependencies:
- **`max_glu_serum` and `a1c_result` ($J = 0.7855$)**: When physicians order comprehensive metabolic workups, both tests are significantly more likely to be co-ordered.
- **`weight` and `medical_specialty` ($J = 0.4834$)**: Surgical specialties demonstrate higher completeness of anthropometric documentation than emergency holding units.
- **`admission_type_id` and `a1c_result` ($\chi^2 = 1024.16, p < 10^{-200}$)**: Emergency admissions have twice the testing likelihood of elective surgical admissions.

These empirical dependencies confirm that Track B missingness carries substantial diagnostic signal that must be retained for mortality and readmission risk modeling.
