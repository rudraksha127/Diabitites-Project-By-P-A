# P10: Missing-Value Semantics & Typology Mapping Architecture

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Clinical Informatics Specialist & Healthcare Data Architect  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

In clinical data science, missingness is rarely "Missing Completely at Random" (MCAR). Missingness encodes critical clinical intent and structural constraints: a missing HbA1c result frequently signifies that an admitting physician judged glycemic control to be stable or prioritized other acute diagnostic workups, whereas a missing continuous glucose telemetry point represents an interstitial sensor dropout, pressure-induced attenuation, or transmitter detachment.

Treating all missing values uniformly with generic `NaN` tokens, or prematurely applying statistical imputation (mean imputation, forward-fill, k-NN), destroys clinically actionable signal and risks severe data leakage.

This document defines the 10-tier [`MissingnessTypology`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/canonical_schemas.py#L59-L71) and details its implementation via [`MissingCodeNormalizer`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalize_missing_codes.py) and [`missing_value_mapping.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/missing_value_mapping.yaml).

---

## 2. The 10-Tier Clinical Missingness Typology

```mermaid
flowchart TD
    RawMissing[Source Missing Token or Null] --> SourceContext{Context & Feature Type}
    
    SourceContext -->|Lab Order Not Placed| NotMeasured[NOT_MEASURED: Physician Did Not Order Test]
    SourceContext -->|Form Field Omitted| NotRecorded[NOT_RECORDED: Omitted During Data Entry]
    SourceContext -->|Ambiguous Code '?'| Unknown[UNKNOWN: Unmapped Source Category]
    SourceContext -->|Logically Inapplicable| NotApplicable[NOT_APPLICABLE: Male Pregnancy, etc.]
    SourceContext -->|Feature Absent in Source| StructUnavail[STRUCTURALLY_UNAVAILABLE]
    SourceContext -->|DUA Suppressed| Restricted[RESTRICTED: Privacy / Governance]
    SourceContext -->|Sensor Interstitial Drop| SensorGap[SENSOR_GAP: Telemetry Interruption]
    SourceContext -->|Hardware Transmission Error| SourceFailure[SOURCE_FAILURE: Device Fault]
    SourceContext -->|Pending Audit| Unverified[UNVERIFIED: Validation Pending]
    SourceContext -->|Observed Numeric/String| Present[PRESENT: Value Validated]
```

| Typology Tier | Technical Definition | Source Dataset Manifestation | Downstream Modeling Treatment |
| :--- | :--- | :--- | :--- |
| `PRESENT` | Valid observed measurement | Real numeric or categorical value | Ingested directly into feature matrix |
| `NOT_MEASURED` | Diagnostic test was deliberately not ordered by clinical care team | `max_glu_serum == 'None'`, `A1Cresult == 'None'` (UCI 130) | Distinct categorical level or dedicated missing indicator |
| `NOT_RECORDED` | Required or optional variable omitted during clinical documentation | `weight == '?'` in UCI 130 encounters | Missingness indicator; prospective controlled imputation in P11 |
| `UNKNOWN` | Ambiguous or unmapped source code | `race == '?'`, `payer_code == '?'` | Explicit `"UNKNOWN"` category |
| `NOT_APPLICABLE` | Feature logically irrelevant for patient context | Diet entries during fasting periods | Structural zero / absent indicator |
| `STRUCTURALLY_UNAVAILABLE` | Covariate completely absent from original study design | Continuous insulin logs in raw Shanghai spreadsheets | Feature omitted from Track A schema |
| `RESTRICTED` | Suppressed due to patient privacy or DUA constraints | Date of birth, exact hospital name | Aggregated bracket / proxy encoding |
| `SENSOR_GAP` | Interstitial telemetry signal dropout | Missing 15-minute CGM timestamp rows | Sensor dropout mask; non-imputed in P10 |
| `SOURCE_FAILURE` | Physical sensor error code (e.g. error 373) | Hardware disconnect flags | Quarantined measurement |
| `UNVERIFIED` | Value pending algorithmic or cryptographic audit | New incoming live hospital feed | Ingestion buffer / staging |

---

## 3. Dataset-Specific Mapping Rules

### 3.1 Track A: Shanghai CGM Telemetry
- Blank cells in the CGM column correspond to interstitial telemetry interruptions. They are classified as `SENSOR_GAP`.
- In Prompt 10, valid numerical readings are transformed into canonical records while blank rows are excluded from the continuous numerical telemetry table, maintaining temporal gap continuity through explicit timestamps.

### 3.2 Track B: UCI 130 Inpatient Encounters
- **Laboratory Tests**:
  - `max_glu_serum = 'None'` (94.75% of cohort): mapped to value `"None"`, typology `NOT_MEASURED`.
  - `A1Cresult = 'None'` (83.28% of cohort): mapped to value `"None"`, typology `NOT_MEASURED`.
- **Administrative & Demographic Fields**:
  - `race = '?'` (2.23%): mapped to value `"UNKNOWN"`, typology `UNKNOWN`.
  - `weight = '?'` (96.86%): mapped to value `None`, typology `NOT_RECORDED`.
  - `payer_code = '?'` (39.56%): mapped to value `"UNKNOWN"`, typology `UNKNOWN`.
  - `medical_specialty = '?'` (49.08%): mapped to value `"UNKNOWN"`, typology `UNKNOWN`.

---

## 4. Strict Non-Imputation Invariant

In strict adherence to Prompt 10 requirements:
> **No statistical imputation, forward-fill, backward-fill, linear interpolation, or synthetic value generation was performed during Prompt 10.**

Missing values remain explicitly categorized according to their epistemic reality. Imputation protocols and baseline modeling comparisons are reserved exclusively for subsequent planned stages (Prompt 11+).
