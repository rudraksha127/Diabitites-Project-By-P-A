# MIND-DM: Patient Entity & Longitudinal Event Base Schema (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-002`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Subject:** Patient Identity Architecture, Pseudonymization Protocols & Base Event Contract  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Implements privacy mandates from [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md).

---

## 1. Patient Entity Architecture

The **`PatientRecord`** entity is the root anchor for all longitudinal observations, telemetry, medications, and clinical outcomes for a single research participant.

```
PATIENT ENTITY SPECIFICATION:
┌────────────────────────────────────────────────────────────────────────┐
│ ENTITY: PatientRecord                                                  │
├───────────────────────────────┬────────────────────────────────────────┤
│ Field Name                    │ Type / Format / Constraint             │
├───────────────────────────────┼────────────────────────────────────────┤
│ patient_key                   │ String (Regex: ^MIND-PAT-[a-zA-Z0-9_\-]+$)│
│ source_dataset_id             │ String Enum (SHANGHAI_T1DM, UCI_130...) │
│ source_participant_reference  │ String (e.g. T1D_P01, T2D_P42)         │
│ population_type               │ String (TYPE_1_DIABETES, TYPE_2_...)   │
│ diabetes_type                 │ String (T1D, T2D, UNKNOWN)             │
│ demographic_attributes        │ JSON Object (age_bracket, gender, race)│
│ first_observation_time        │ ISO 8601 UTC Datetime or Null          │
│ last_observation_time         │ ISO 8601 UTC Datetime or Null          │
│ cohort_membership             │ String (TRACK_A_DEV, TRACK_B_DEV...)   │
│ record_status                 │ String (ACTIVE, SUPERSEDED, INACTIVE)  │
│ provenance_reference          │ Foreign Key -> ProvenanceRecord        │
└───────────────────────────────┴────────────────────────────────────────┘
```

### 1.1 Strict Privacy & Pseudonymization Rules
1. **Zero Real-World Identifiers**: Real-world medical record numbers (MRN), social security numbers (SSN), patient names, or raw hospital accession numbers are strictly prohibited from entering canonical schemas.
2. **Automated PHI Rejection**: The `PatientRecord` Pydantic validator inspects all incoming `patient_key` strings and automatically throws a `ValidationError` if forbidden substrings (e.g., `mrn`, `ssn`, `name`, `id_card`) are detected.
3. **Pseudonymization $\neq$ Anonymization**: In compliance with GDPR Recital 26 and HIPAA Safe Harbor, pseudonymized records remain protected health data. Salted lookup tables linking raw source files to `patient_key` values are stored in restricted air-gapped configuration stores with encrypted access controls.
4. **Explicit Representation of Demographic Unknowns**: Demographic missingness must never be silently imputed. Missing age or race is recorded as an explicit `"UNKNOWN"` categorical token.

---

## 2. Longitudinal Base Event Contract (`EventBase`)

In an event-driven architecture, every observation, laboratory test, medication order, diagnosis, and sensor ping shares a common temporal and provenance contract:

```
COMMON EVENT CONTRACT (EventBase):
┌────────────────────────────────────────────────────────────────────────┐
│ BASE ENTITY: EventBase                                                 │
├───────────────────────────────┬────────────────────────────────────────┤
│ Field Name                    │ Clinical Definition & Function         │
├───────────────────────────────┼────────────────────────────────────────┤
│ event_id                      │ Unique Event UUID (e.g. EVT-01HQ...)   │
│ patient_key                   │ Foreign key -> PatientRecord           │
│ source_dataset_id             │ Dataset origin identifier              │
│ event_type                    │ EventType Enum                         │
│ event_time                    │ Datetime: When clinical event occurred │
│ recorded_time                 │ Datetime: When logged into system      │
│ effective_start_time          │ Datetime: Start of treatment window    │
│ effective_end_time            │ Datetime: End of treatment window      │
│ timestamp_precision           │ TimestampPrecision Enum                │
│ timezone_information          │ Local timezone string (e.g. Asia/Shanghai)│
│ event_source                  │ EventSource Enum                       │
│ source_record_reference       │ Pointer to raw row/cell index          │
│ original_value                │ Raw unparsed source value              │
│ original_unit                 │ Raw unparsed source unit               │
│ canonical_value               │ Standardized, type-safe value          │
│ canonical_unit                │ Standardized UCUM unit                 │
│ data_quality_status           │ DataQualityStatus Enum                 │
│ missingness_status            │ MissingnessTypology Enum               │
│ provenance_reference          │ Foreign key -> ProvenanceRecord        │
│ schema_version                │ Contract version (1.0.0)               │
└───────────────────────────────┴────────────────────────────────────────┘
```

---

## 3. Critical Temporal Distinctions

Clinical machine learning often introduces catastrophic temporal leakage by conflating distinct time concepts. MIND-DM enforces strict semantic separation:

### 3.1 `event_time` vs `recorded_time` vs `effective_start/end_time`
- **`event_time`**: The biological or physical moment when the measurement or clinical phenomenon occurred (e.g. the 15-minute interstitial glucose reading at 14:15, or the moment blood was drawn for HbA1c at 09:30).
- **`recorded_time`**: The administrative timestamp when the physician, nurse, or EHR batch process committed the record to disk (e.g. laboratory results signed at 17:45). Models predicting real-time clinical decisions must not access values where $\text{recorded\_time} > t_0$, even if $\text{event\_time} \le t_0$.
- **`effective_start_time` / `effective_end_time`**: The documented clinical window over which a state, disease, or treatment is active (e.g. insulin infusion started at 10:00 and stopped at 16:00).

---

## 4. Timestamp Precision & Timezone Integrity

### 4.1 Timestamp Precision Hierarchy
EHR and sensor datasets arrive with wildly divergent temporal resolutions. MIND-DM supports explicit precision flags:

$$\text{TimestampPrecision} \in \{\text{EXACT\_TIMESTAMP},\ \text{MINUTE\_ONLY},\ \text{HOUR\_ONLY},\ \text{DATE\_ONLY},\ \text{MONTH\_ONLY},\ \text{YEAR\_ONLY},\ \text{UNKNOWN}\}$$

- **No Artificial Interpolation**: If a hospital admission is recorded with `DATE_ONLY` (e.g. `2004-03-12`), the system does **not** invent a fake time such as `00:00:00` or `12:00:00`. The precision flag remains `DATE_ONLY`.

### 4.2 Timezone Preservation
- Real-world medical telemetry must never be blindly cast into UTC without recording source timezones.
- Shanghai CGM datasets operate in China Standard Time (`Asia/Shanghai`, UTC+8).
- UCI 130 inpatient records operate across multiple US timezones (`America/New_York`, `America/Chicago`).
- The `timezone_information` field records the documented geographic timezone to ensure circadian curves (06:00 breakfast, 22:00 sleep) correctly align with local biological time.
