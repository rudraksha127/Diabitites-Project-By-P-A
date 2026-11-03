# MIND-DM: Cross-Table & Relational Entity Architecture
## Document ID: `P06_RELATIONSHIP_DIAGRAMS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Executed & Audited  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P06_SCHEMA_INSPECTION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P06_SCHEMA_INSPECTION.md) | [relationship_registry.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/relationship_registry.yaml)

---

## 1. Executive Summary

This document formalizes the candidate primary keys, foreign keys, table cardinalities, and relational constraints across all project datasets. Large-scale data joins are avoided at this stage to prevent premature state mutation; all relationships are documented as verified or candidate logical linkages.

---

## 2. Relational Diagram: Track A Shanghai Cohorts

In the Shanghai datasets, patient baseline demographics and clinical laboratory parameters are stored in summary tables, while high-frequency continuous glucose signals are stored in individual participant spreadsheets:

```mermaid
erDiagram
    SHANGHAI_SUMMARY_TABLE {
        string Patient_Number PK "Format: {patient_id}_{session}_{date}"
        int Gender "1=Female, 2=Male"
        int Age "Years"
        float BMI "kg/m^2"
        float HbA1c "mmol/mol"
        float Fasting_C_peptide "nmol/L"
        float eGFR "mL/min/1.73m^2"
        string Hypoglycemic_Agents "Baseline Regimen"
    }

    PATIENT_CGM_WORKBOOK {
        datetime Date PK "15-minute continuous timestamps"
        float CGM_Glucose "Interstitial glucose (mg/dL)"
        float CBG_Reference "Fingerstick capillary glucose"
        float Blood_Ketone "Serum ketone (mmol/L)"
        string Dietary_Intake "Prandial meal log"
        float Insulin_Dose_SC "Subcutaneous injection (IU)"
        float CSII_Bolus "Pump prandial bolus (IU)"
        float CSII_Basal "Pump basal rate (IU/h)"
        string Oral_Agents "Non-insulin antidiabetic drugs"
    }

    SHANGHAI_SUMMARY_TABLE ||--|| PATIENT_CGM_WORKBOOK : "1:1 Linkage via Patient Number / Filename"
```

* **Join Restriction:** `Patient Number` matches the workbook filename prefix. Shanghai T1D and T2D cohorts are strictly independent populations; cross-cohort joins on patient number are invalid.

---

## 3. Relational Diagram: Track B Baseline — UCI Diabetes 130-US Hospitals

The UCI database features a longitudinal patient-to-encounter hierarchy linked to dimensional clinical concept dictionaries:

```mermaid
erDiagram
    PATIENT_ENTITY {
        int patient_nbr PK "Unique longitudinal patient identifier"
        string race "Demographic race"
        string gender "Biological sex"
    }

    HOSPITAL_ENCOUNTER {
        int encounter_id PK "Unique hospital admission event"
        int patient_nbr FK "Links to patient entity"
        int admission_type_id FK "Links to admission dictionary"
        int discharge_disposition_id FK "Links to discharge dictionary"
        int admission_source_id FK "Links to referral dictionary"
        int time_in_hospital "Stay length (1-14 days)"
        string A1Cresult "HbA1c test result category"
        string readmitted "Outcome: <30, >30, NO"
    }

    ADMISSION_TYPE_LOOKUP {
        int admission_type_id PK "Code 1-8"
        string description "Emergency, Urgent, Elective, etc."
    }

    DISCHARGE_DISPOSITION_LOOKUP {
        int discharge_disposition_id PK "Code 1-30"
        string description "Home, SNF, Expired, Hospice, etc."
    }

    ADMISSION_SOURCE_LOOKUP {
        int admission_source_id PK "Code 1-26"
        string description "Physician referral, ER, Clinic, etc."
    }

    PATIENT_ENTITY ||--|{ HOSPITAL_ENCOUNTER : "1:N Repeat Admissions (Longitudinal)"
    ADMISSION_TYPE_LOOKUP ||--o{ HOSPITAL_ENCOUNTER : "Dimensional Lookup"
    DISCHARGE_DISPOSITION_LOOKUP ||--o{ HOSPITAL_ENCOUNTER : "Dimensional Lookup"
    ADMISSION_SOURCE_LOOKUP ||--o{ HOSPITAL_ENCOUNTER : "Dimensional Lookup"
```

* **Longitudinal Cardinality:** 71,518 unique patients map to 101,766 hospitalizations ($1\text{ to }40\text{ encounters per patient}$).
* **Join Invariant:** `patient_nbr` is a nominal pseudo-anonymized identifier and cannot be joined to outside clinical databases.

---

## 4. Relational Diagram: Target Track B Gold Standard — SIDIAP (OMOP CDM)

The target Catalan primary care registry conforms to the Observational Medical Outcomes Partnership (OMOP) Common Data Model star-schema:

```mermaid
erDiagram
    PERSON {
        bigint person_id PK "Unique longitudinal citizen key"
        int gender_concept_id "SNOMED / OMOP gender code"
        int year_of_birth "Birth year"
    }

    VISIT_OCCURRENCE {
        bigint visit_occurrence_id PK "Primary care encounter"
        bigint person_id FK "Links to person"
        date visit_start_date "Encounter date"
    }

    DRUG_EXPOSURE {
        bigint drug_exposure_id PK "Pharmacy dispensation"
        bigint person_id FK "Links to person"
        int drug_concept_id "ATC drug classification code"
        date drug_exposure_start_date "Fulfillment date"
        float days_supply "Prescription duration"
    }

    MEASUREMENT {
        bigint measurement_id PK "Lab test observation"
        bigint person_id FK "Links to person"
        int measurement_concept_id "LOINC / OMOP code (e.g. HbA1c)"
        float value_as_number "Quantitative result"
        date measurement_date "Lab collection date"
    }

    CONDITION_OCCURRENCE {
        bigint condition_occurrence_id PK "Clinical diagnosis event"
        bigint person_id FK "Links to person"
        int condition_concept_id "ICD-10-CM / SNOMED code"
        date condition_start_date "Diagnosis date"
    }

    PERSON ||--|{ VISIT_OCCURRENCE : "1:N Encounters"
    PERSON ||--|{ DRUG_EXPOSURE : "1:N Retail Dispensations"
    PERSON ||--|{ MEASUREMENT : "1:N Serial Biomarkers"
    PERSON ||--|{ CONDITION_OCCURRENCE : "1:N Comorbidities & Complications"
```

* **Status:** Institutional CEIC review required; mock interfaces deployed in [`src/mind_dm/data_engineering/schemas.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/schemas.py) to enable end-to-end unit test simulation.
