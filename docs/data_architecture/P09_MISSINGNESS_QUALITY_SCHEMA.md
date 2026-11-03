# MIND-DM: Missingness Taxonomy & Data Quality Schema (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-006`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Subject:** Explicit Missingness Representation, Sensor Anomaly Audit Contracts & Epistemic Boundaries  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Implements findings from [P07_MISSINGNESS_ANALYSIS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_MISSINGNESS_ANALYSIS.md) and [P07_NOISE_AND_OUTLIER_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_NOISE_AND_OUTLIER_REPORT.md).

---

## 1. Explicit Data Absence Representation

In standard data science pipelines, missing data is represented as an uninformative `NaN` or `null`. In clinical systems, conflating a test that was **never ordered** with a measurement that was **lost in transmission** or an attribute that is **legally suppressed** corrupts downstream model learning.

MIND-DM formalizes a **10-category missingness typology**:

```
MISSINGNESS TYPOLOGY:
┌───────────────────────────┬────────────────────────────────────────────┐
│ Missingness Typology      │ Clinical / Technical Generating Mechanism  │
├───────────────────────────┼────────────────────────────────────────────┤
│ 1. PRESENT                │ Measurement successfully recorded & valid  │
│ 2. NOT_MEASURED           │ Clinical test not ordered by physician     │
│ 3. NOT_RECORDED           │ Scale weighing/vital omitted during intake │
│ 4. UNKNOWN                │ Categorical code unmapped or unrecorded    │
│ 5. NOT_APPLICABLE         │ Logically inapplicable (e.g. pump bolus)   │
│ 6. STRUCTURALLY_UNAVAIL   │ Feature absent from source dataset schema  │
│ 7. RESTRICTED             │ Suppressed by institutional DUA / privacy  │
│ 8. SENSOR_GAP             │ Telemetry transmission interruption        │
│ 9. SOURCE_FAILURE         │ Hardware failure or battery depletion      │
│ 10. UNVERIFIED            │ Pending cryptographic provenance audit     │
└───────────────────────────┴────────────────────────────────────────────┘
```

---

## 2. Epistemic Separation: Record-Level State vs Dataset Mechanism

A vital methodological rule enforced in Prompt 09:
$$\mathbf{Never\ label\ an\ individual\ patient\ row\ as\ "MCAR",\ "MAR",\ or\ "MNAR".}$$

- **Record-Level Contract**: An individual event record documents only its observable state: e.g. `missingness_status: MissingnessTypology.NOT_MEASURED`.
- **Dataset / Experiment Level**: Missing data mechanisms (MCAR, MAR, MNAR) describe the mathematical distribution of missingness across populations (as established in P07, where HbA1c testing is proven to be MNAR). These assumptions are parameterized in experiment configs, never stamped onto individual clinical records.

---

## 3. Observation Data Quality Entity (`DataQualityRecord`)

To support fine-grained filtering and explainability without altering raw telemetry, observation-level quality metrics are maintained in an independent audit entity:

```
DATA QUALITY ENTITY:
┌────────────────────────────────────────────────────────────────────────┐
│ ENTITY: DataQualityRecord                                              │
├───────────────────────────────────┬────────────────────────────────────┤
│ quality_id                        │ Unique Quality Record UUID         │
│ target_entity_type                │ CGM_OBSERVATION, CLINICAL_OBS...   │
│ target_entity_id                  │ Foreign Key -> event_id            │
│ rate_of_change_mg_dl_min          │ Calculated dG/dt                   │
│ is_statistical_outlier_iqr        │ Beyond Tukey 1.5xIQR fence         │
│ is_physiological_extreme          │ Severe hypo (<54) or hyper (>250)  │
│ is_pisa_compression_suspect       │ Nocturnal transient dip heuristic  │
│ is_sensor_jump                    │ |dG/dt| > 5.0 mg/dL/min            │
│ quality_tier                      │ TIER_1_HIGH, TIER_2_MOD, TIER_3... │
│ quality_audit_timestamp           │ Automated Audit Datetime           │
└───────────────────────────────────┴────────────────────────────────────┘
```

---

## 4. Distinguishing Natural Missingness from Synthetic Corruption

To support Track A robustness research:
- **Natural Missingness**: Documented sensor gaps occurring in real patient telemetry (`provenance_type: OBSERVED`, `missingness_status: SENSOR_GAP`).
- **Simulated Missingness**: Artificially masked intervals (e.g. 1h, 2h, 4h gaps) introduced during experiment benchmarks (`provenance_type: SIMULATED_CORRUPTION`, `data_quality_status: SIMULATED_MISSING`).
- Models must maintain a strict partition: simulated corruption records are never stored in the canonical observational repository.
