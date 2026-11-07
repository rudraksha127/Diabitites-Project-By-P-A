# MIND-DM: Cohort Flow & Attrition Protocol (V2-P21)

**Standard:** STROBE (Strengthening the Reporting of Observational Studies in Epidemiology) & CONSORT compliant cohort selection  
**Status:** Frozen v1.0  
**Phase:** Phase 5 — Modeling & Clinical Machine Learning Governance  

---

## 1. Executive Summary

This document establishes the authoritative cohort definition, filtering criteria, and attrition flow for the four experimental tracks of MIND-DM. To eliminate immortal time bias, ensure distinct patient accounting, and prevent clinical target contamination, all exclusion rules are mathematically and clinically documented below.

### Summary Cohort Accounting

| Track ID | Cohort Name | Modality | Initial Encounters (Patients) | Final Encounters (Patients) | Primary Endpoint | Positive Events (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Track A1** | Shanghai T1DM | CGM (15-min) | 15,695 (12) | 15,695 (12) | Nocturnal Hypoglycemia (<54 mg/dL) | 372 (2.37%) |
| **Track A2** | Shanghai T2DM | CGM (15-min) | 112,287 (105) | 112,287 (105) | Glycemic Excursion (TBR/TAR) | 43,680 (38.90%) |
| **Track B1** | UCI 130 Inpatient | Multi-Center EHR | 101,766 (71,518) | 99,343 (69,990) | Acute 30-Day Readmission (<30) | 11,208 (11.28%) |
| **Track B2** | Synthetic India | Outpatient Longitudinal | 59,774 (5,000) | 59,774 (5,000) | Glycemic Deterioration (HbA1c $\ge$ 8.0%) | 18,530 (31.00%) |

---

## 2. Track B1: UCI 130 Inpatient Diabetes Cohort Flow

### Clinical Rationale for Attrition
1. **Initial Acquisition:** 101,766 hospital encounters from 130 US hospitals (1999–2008) with documented diabetes.
2. **Mortality & Hospice Exclusion:** Patients discharged to hospice (disposition IDs 13, 14) or who expired in-hospital (disposition IDs 11, 19, 20, 21) cannot experience an outpatient acute readmission. Including them induces severe **immortal time bias** and distorts readmission risk estimators.
3. **Valid Acute Length of Stay (1–14 days):** Encounters $<1$ day represent outpatient observation holds; encounters $>14$ days represent chronic subacute custodial care with unrepresentative baseline covariates.
4. **Laboratory Surveillance:** Encounters without at least 1 laboratory observation reflect administrative billing artifacts rather than active clinical acute management.

### CONSORT / STROBE Flow Diagram

```mermaid
graph TD
    A["Initial UCI 130 Inpatient Encounters<br>N = 101,766 records (71,518 patients)"] --> B{"Discharge Disposition Check<br>Exclude in-hospital death / hospice"}
    B -- "Disposition in {11, 13, 14, 19, 20, 21}<br>Excluded: 2,423 records (1,528 patients)" --> Ex1["Excluded: In-Hospital Expiration & Hospice"]
    B -- Retained --> C["Surviving Inpatient Cohort<br>N = 99,343 records (69,990 patients)"]
    C --> D{"Acute Length of Stay Check<br>1 <= time_in_hospital <= 14"}
    D -- "Outside 1-14 days<br>Excluded: 0 records" --> Ex2["Excluded: Stays > 14 days"]
    D -- Retained --> E["Valid Acute Stay Cohort<br>N = 99,343 records (69,990 patients)"]
    E --> F{"Laboratory Surveillance Check<br>num_lab_procedures >= 1"}
    F -- "num_lab_procedures == 0<br>Excluded: 0 records" --> Ex3["Excluded: Zero Lab Encounters"]
    F -- Retained --> G["FINAL ANALYTIC COHORT (Track B1)<br>N = 99,343 records (69,990 distinct patients)<br>Positive Endpoint (<30 Readmit): 11,208 (11.28%)"]
```

### Attrition Table (Track B1)

| Step | Filter Description | Records Remaining | Patients Remaining | Records Excluded | Patients Excluded |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Initial Acquired Records | 101,766 | 71,518 | 0 | 0 |
| **2** | Exclude In-Hospital Death & Hospice | 99,343 | 69,990 | 2,423 | 1,528 |
| **3** | Valid Acute Stay (1–14 days) | 99,343 | 69,990 | 0 | 0 |
| **4** | Laboratory Surveillance ($\ge 1$ lab) | 99,343 | 69,990 | 0 | 0 |
| **Final**| **Analytic Inpatient Cohort** | **99,343** | **69,990** | **2,423** | **1,528** |

---

## 3. Track B2: Synthetic Indian Outpatient Longitudinal Cohort Flow

### Clinical Rationale for Attrition
1. **Initial Acquisition:** 59,774 longitudinal outpatient visits across 5,000 distinct Indian adult T2DM patients.
2. **Longitudinal Surveillance Requirement:** True trajectory modeling requires at least 3 distinct clinical visits ($t_0, t_1, t_2$) across a multi-year horizon to establish baseline, trend, and response.
3. **Laboratory Documentation:** Encounters must have verified glycemic laboratory values ($\text{HbA1c}$) to assess deterioration.

### CONSORT Flow Diagram

```mermaid
graph TD
    A["Initial Synthetic Indian Outpatient Records<br>N = 59,774 visits (5,000 distinct patients)"] --> B{"Minimum Visit Count<br>Visits per patient >= 3"}
    B -- "< 3 visits<br>Excluded: 0 patients" --> Ex1["Excluded: Insufficient Follow-Up"]
    B -- Retained --> C["Sufficient Longitudinal Follow-Up<br>N = 59,774 visits (5,000 patients)"]
    C --> D{"Documented Glycemic Lab<br>HbA1c measurement present"}
    D -- "Missing HbA1c<br>Excluded: 0 visits" --> Ex2["Excluded: Missing Endpoint"]
    D -- Retained --> E["FINAL ANALYTIC COHORT (Track B2)<br>N = 59,774 visits (5,000 distinct patients)<br>Positive Endpoint (HbA1c >= 8.0%): 18,530 (31.00%)"]
```

---

## 4. Track A1 & A2: Continuous Glucose Monitoring (CGM) Cohorts

### Strict T1D / T2D Cohort Isolation Invariant
MIND-DM enforces strict biological and mathematical segregation between Type 1 and Type 2 Diabetes Mellitus:
- **Type 1 Diabetes Mellitus (Track A1):** Absolute endogenous insulin deficiency; rapid glycemic swings; high nocturnal hypoglycemia risk; low sample size ($N=12$).
- **Type 2 Diabetes Mellitus (Track A2):** Relative insulin deficiency with insulin resistance; postprandial glycemic excursions; higher sample size ($N=105$).
- **Rule:** Under no circumstances are Track A1 and Track A2 telemetry merged or pooled into a single undifferentiated model. They are trained, tuned, and evaluated independently.

```mermaid
graph TD
    A["Shanghai CGM Dataset (N = 127,982 readings)"] --> B{"Etiological Diagnosis Stratification"}
    B -- "Type 1 Diabetes (T1D)" --> C["Track A1 Cohort<br>N = 15,695 readings (12 patients)<br>Mean sensor duration: 10.22 days"]
    B -- "Type 2 Diabetes (T2D)" --> D["Track A2 Cohort<br>N = 112,287 readings (105 patients)<br>Mean sensor duration: 10.73 days"]
```

---

## 5. Distinct Patient Accounting Verification

In all downstream evaluation, metrics and splitting protocols:
- Record-level counts never substitute for distinct patient identifiers.
- Clustered or longitudinal encounters belonging to the same patient (`patient_nbr` or `patient_id`) are permanently grouped together in train/val/test splits (Group-K-Fold) to prevent **patient-level leakage**.
