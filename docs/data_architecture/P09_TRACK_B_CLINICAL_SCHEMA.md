# MIND-DM: Track B Clinical & Laboratory Observation Schema (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-004`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Track:** Track B — Longitudinal Type 2 Diabetes & Inpatient Risk Intelligence  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Implements specifications from [P08_TRACK_B_COHORT_SPECIFICATION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_TRACK_B_COHORT_SPECIFICATION.md) and [P07_MISSINGNESS_ANALYSIS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_MISSINGNESS_ANALYSIS.md).

---

## 1. Track B Clinical Observation Architecture

Track B processes episodic inpatient electronic health records and laboratory panels. Unlike continuous telemetry, laboratory observations are:
- **Discontinuous & Sporadic**: Drawn only when clinically indicated or ordered during an admission.
- **Multimodal**: Spanning quantitative chemistries, semi-quantitative strips, and ordinal test categories (`Norm`, `>7`, `>8`).
- **High-Dimensional**: Encompassing renal, metabolic, hepatic, and hematologic biomarkers.

---

## 2. Clinical Observation Entity (`ClinicalObservationRecord`)

```
CLINICAL OBSERVATION ENTITY (ClinicalObservationRecord):
┌────────────────────────────────────────────────────────────────────────┐
│ ENTITY: ClinicalObservationRecord (Extends EventBase)                  │
├───────────────────────────────┬────────────────────────────────────────┤
│ Field Name                    │ Clinical Definition & Mapping          │
├───────────────────────────────┼────────────────────────────────────────┤
│ event_id                      │ Unique Event UUID                      │
│ patient_key                   │ Foreign Key -> PatientRecord           │
│ event_time                    │ Datetime: Specimen draw timestamp      │
│ recorded_time                 │ Datetime: Lab result sign-off time     │
│ measurement_name              │ Canonical analyte name                 │
│ loinc_code                    │ Standard LOINC identifier              │
│ measurement_code              │ Source hospital EHR local lab code     │
│ original_value                │ Raw unparsed source string (e.g. ">8") │
│ original_unit                 │ Raw recorded unit                      │
│ canonical_value               │ Standardized float or category token   │
│ canonical_unit                │ Harmonized UCUM clinical unit          │
│ reference_range               │ Documented laboratory normal range     │
│ measurement_method            │ HPLC, ENZYMATIC_ASSAY, STRIP           │
│ specimen_type                 │ SERUM, WHOLE_BLOOD, PLASMA, URINE      │
│ observation_status            │ FINAL, PRELIMINARY, NOT_ORDERED        │
│ missingness_status            │ PRESENT, NOT_MEASURED, UNKNOWN         │
│ provenance_reference          │ Foreign Key -> ProvenanceRecord        │
└───────────────────────────────┴────────────────────────────────────────┘
```

---

## 3. Canonical Laboratory Analytes & Vocabulary Mapping

| Measurement Name | Target Analyte | Standard LOINC Code | Canonical Unit | Typical Clinical Range | Acquired Source Dataset |
|---|---|---|---|---|---|
| **`A1Cresult`** | Glycated Hemoglobin (HbA1c) | `4548-4` | `%` (or ordinal) | Ordinal: `Norm`, `>7`, `>8` | UCI 130 (16.72% ordered) |
| **`max_glu_serum`** | Peak Serum Glucose | `2345-7` | `mg/dL` (or ordinal) | Ordinal: `Norm`, `>200`, `>300` | UCI 130 (5.25% ordered) |
| **`fasting_glucose`** | Fasting Blood Glucose (FBG) | `1558-6` | `mmol/L` | 3.9 – 6.1 mmol/L | Shanghai T1D/T2D Baseline |
| **`serum_creatinine`**| Serum Creatinine | `2160-0` | `μmol/L` | 45 – 104 μmol/L | Shanghai T1D/T2D Baseline |
| **`egfr_ckd_epi`** | Estimated GFR | `33914-3` | `mL/min/1.73m²` | 90 – 120 mL/min/1.73m² | Shanghai T1D/T2D Baseline |
| **`total_cholesterol`**| Total Serum Cholesterol | `2093-3` | `mmol/L` | < 5.2 mmol/L | Shanghai T1D/T2D Baseline |
| **`triglycerides`** | Fasting Serum Triglycerides | `2571-8` | `mmol/L` | < 1.7 mmol/L | Shanghai T1D/T2D Baseline |
| **`serum_hdl`** | High-Density Lipoprotein | `2085-9` | `mmol/L` | > 1.0 mmol/L | Shanghai T1D/T2D Baseline |
| **`serum_ldl`** | Low-Density Lipoprotein | `13457-7` | `mmol/L` | < 2.6 mmol/L | Shanghai T1D/T2D Baseline |

---

## 4. Methodological Invariants for Clinical Labs

1. **No Inference of Units from Column Headers**:
   - If an EHR field contains `"glucose"` without a unit column, the system does not guess whether it is `mg/dL` or `mmol/L`. It checks the numerical magnitude against biological plausibility thresholds and records `original_unit: UNKNOWN` until verified.
2. **No Invention of Reference Ranges**:
   - Reference ranges vary by hospital instrument, manufacturer reagent kit, and patient age. If the raw dataset does not provide an explicit reference range, `reference_range` is preserved as `None`.
3. **Explicit Representation of Unmeasured Tests**:
   - In UCI 130, 83.28% of encounters did not receive an HbA1c test. This is stored with `observation_status: "NOT_ORDERED"` and `missingness_status: MissingnessTypology.NOT_MEASURED`.
   - **Crucial Rule**: The absence of an order must never be imputed with the mean of measured tests. It represents a valid clinical state where the treating physician judged chronic glycemic testing unnecessary.
