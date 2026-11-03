# P10: Track B Transformation Dossier — UCI 130 Hospital Encounters

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Hospital EHR Data Architect & Clinical Informatics Engineer  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Track B addresses longitudinal hospital care, medication regimen dynamics, inpatient laboratory surveillance, and acute 30-day readmission prediction across diverse acute facilities. This dossier documents the canonical transformation applied to the UCI 130 10-Year Diabetes Inpatient Dataset (`UCI_130_US_HOSPITALS`), transforming raw episodic CSV tables into normalized, event-oriented Parquet datasets.

---

## 2. Ingestion & Transformation Metrics

| Metric | Raw Value | Canonical Value | Status / Action |
| :--- | :--- | :--- | :--- |
| **Total Inpatient Encounters** | 101,766 | 101,766 | 100% Ingested |
| **Unique Patients** | 71,518 | 71,518 | Longitudinal repeated encounters preserved |
| **In-Hospital Mortality / Hospice Dispositions** | 2,423 (2.38%) | 2,423 | Quarantined from readmission cohort; logged in manifest |
| **Length of Stay Violations ($<1$ or $>14$ d)** | 0 | 0 | 100% Adhere to protocol |
| **Lab Tests Unmeasured (`max_glu_serum`)** | 96,420 (94.75%) | 96,420 | Mapped to `NOT_MEASURED` |
| **Lab Tests Unmeasured (`A1Cresult`)** | 84,748 (83.28%) | 84,748 | Mapped to `NOT_MEASURED` |
| **Demographic Codes Unrecorded (`weight = '?'`)** | 98,569 (96.86%) | 98,569 | Mapped to `None` (`NOT_RECORDED`) |
| **Demographic Codes Unknown (`race = '?'`)** | 2,273 (2.23%) | 2,273 | Mapped to `"UNKNOWN"` (`UNKNOWN`) |
| **Payer Code Missing (`payer_code = '?'`)** | 40,256 (39.56%) | 40,256 | Mapped to `"UNKNOWN"` (`UNKNOWN`) |
| **Medical Specialty Missing (`'?'`)** | 49,949 (49.08%) | 49,949 | Mapped to `"UNKNOWN"` (`UNKNOWN`) |
| **Active Medication Events Extracted** | — | **120,054** | Mapped from 23 antidiabetic agents |
| **Exact Duplicate Encounters** | 0 | 0 | 100% Unique Encounters |
| **Output Parquet: Encounters** | `data/canonical/track_b/uci_130/encounters.parquet` | **101,766 rows** |
| **Output Parquet: Medications** | `data/canonical/track_b/uci_130/medications.parquet` | **120,054 rows** |

---

## 3. Transformation Workflow

```mermaid
flowchart TD
    RawCSV["Raw diabetic_data.csv (101,766 rows)"] --> ParseRow[Parse Encounter Attributes]
    
    ParseRow --> CheckDisposition{Discharge Disposition in 11, 13, 14, 19, 20, 21?}
    CheckDisposition -->|Yes: Expired or Hospice| QuarantineMortality[Quarantine from Readmission Cohort]
    CheckDisposition -->|No: Eligible Discharge| EligibleEnc[Retain in Readmission Surveillance Pool]
    
    QuarantineMortality --> BuildEncounter[Construct Canonical Encounter Record]
    EligibleEnc --> BuildEncounter
    
    BuildEncounter --> MapDemographics[Map Missing Codes: ?, None]
    MapDemographics --> EncParquet["data/canonical/track_b/uci_130/encounters.parquet"]
    
    ParseRow --> ExtractMeds[Scan 23 Diabetes Medication Columns]
    ExtractMeds --> ActiveCheck{Medication != 'No'?}
    ActiveCheck -->|Yes| MapRegimen[Map Status: Steady, Up, Down]
    ActiveCheck -->|No| SkipMed[Omit Inactive Drug]
    
    MapRegimen --> MedParquet["data/canonical/track_b/uci_130/medications.parquet"]
```

---

## 4. Medication Event Extraction (23 Antidiabetic Drugs)

The pipeline scanned all 23 antidiabetic agents documented in the UCI 130 database:
- **Insulin**: Subcutaneous human and analogue insulins.
- **Biguanides**: Metformin.
- **Sulfonylureas**: Glimepiride, Glipizide, Glyburide, Chlorpropamide, Tolbutamide, Acetohexamide, Tolazamide.
- **Thiazolidinediones (TZDs)**: Pioglitazone, Rosiglitazone, Troglitazone.
- **Meglitinides**: Repaglinide, Nateglinide.
- **Alpha-Glucosidase Inhibitors**: Acarbose, Miglitol.
- **Combination Agents**: Glyburide-Metformin, Glipizide-Metformin, Glimepiride-Pioglitazone, Metformin-Rosiglitazone, Metformin-Pioglitazone.
- **Incretin/Other**: Citoglipton, Examide.

Each documented active medication was extracted as an independent canonical [`RegimenChangeEvent`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/canonical_schemas.py#L286-L294):
- Status `'Steady'`: mapped to `MAINTAINED_STEADY` (108,443 events).
- Status `'Up'`: mapped to `DOSE_INCREASE` (6,378 events).
- Status `'Down'`: mapped to `DOSE_DECREASE` (5,233 events).

Total extracted medication events: **120,054 records**.

---

## 5. In-Hospital Mortality & Hospice Quarantining

To prevent severe bias in 30-day readmission prediction models, encounters culminating in patient death or discharge to medical/home hospice are quarantined from the primary readmission cohort:
- Disposition 11: Expired in hospital (1,642 encounters)
- Disposition 13: Hospice / home (399 encounters)
- Disposition 14: Hospice / medical facility (139 encounters)
- Disposition 19: Expired at home (8 encounters)
- Disposition 20: Expired in a medical facility (2 encounters)
- Disposition 21: Expired, place unknown (233 encounters)
- **Total Quarantined**: **2,423 encounters (2.38%)**.

All 2,423 records are persisted in the canonical encounter store with `inpatient_mortality = True` and documented in `data/quarantine/quarantine_manifest_RUN_20261103T162241Z.json`. This enables secondary mortality prediction modeling while strictly isolating the acute readmission study population.
