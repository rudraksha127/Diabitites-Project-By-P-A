# MIND-DM: Longitudinal Patient Timeline Architecture (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-009`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Subject:** Chronological Event Organization, Conflict Resolution & Columnar Storage Design  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Synthesizes architecture decisions from [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) and [P08_PREDICTION_WINDOW_PROTOCOL.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_PREDICTION_WINDOW_PROTOCOL.md).

---

## 1. Executive Summary & Purpose

The **Longitudinal Patient Timeline Architecture** defines how disparate clinical events—high-frequency interstitial sensor measurements, sporadic laboratory chemistries, bedside insulin injections, hospital admissions, and diagnostic codes—are sequenced into an immutable, chronologically ordered patient history.

```
MULTI-SCALE PATIENT TIMELINE:
Time Axis ──>
[Hospital Admission] ──────────────────────────────────────────────────────────> [Discharge]
  │                     │                 │                  │                     │
  ├─ Labs Drawn (08:00) ├─ Meal (12:00)   ├─ Insulin (12:05) ├─ CGM (Every 15m)    └─ 30d Readmission Horizon
  │  HbA1c = >8         │  Carbs = 65g    │  Dose = 6 units  │  G(t) = 145 mg/dL      Index t0 -> 30d outcome
```

---

## 2. Temporal Collation & Event Ordering Hierarchy

When collating heterogeneous clinical events into a unified sequence, identical timestamps frequently occur (e.g. an admission order, a blood draw, and an initial medication order all logged at `10:00:00`).

To ensure deterministic sequence processing and prevent circular dependencies, MIND-DM enforces a **Canonical Precedence Hierarchy**:

| Priority Rank | Event Category (`event_type`) | Ordering Rationality |
|---|---|---|
| **1 (Highest)** | `ENCOUNTER_EPISODE` (Admission) | Sets the clinical setting, inpatient context, and admitting acuity. |
| **2** | `DIAGNOSIS_RECORD` (Admitting) | Establishes the documented clinical baseline indication. |
| **3** | `LABORATORY_RESULT` / `CLINICAL_OBSERVATION` | Baseline diagnostic state preceding intervention. |
| **4** | `CGM_MEASUREMENT` | Ambient physiological state at timestamp $t$. |
| **5** | `MEDICATION_PRESCRIPTION` | Clinical treatment intention. |
| **6** | `MEDICATION_ADMINISTRATION` | Physical delivery of therapeutic drug (e.g. insulin bolus). |
| **7** | `REGIMEN_CHANGE` | Documented dose titration or therapeutic substitution. |
| **8** | `DIAGNOSIS_RECORD` (Discharge) | Finalized billing diagnoses at conclusion of encounter. |
| **9 (Lowest)** | `OUTCOME_EVENT` | Evaluated prospectively after index events. |

---

## 3. Handling Complex Clinical Timeline Edge Cases

### 3.1 Date-Only Records vs High-Frequency Timestamps
In Track B (UCI 130), hospital stays are documented in integer days ($1 \le \text{LOS} \le 14\text{ days}$) without clock timestamps.
- **Rule**: MIND-DM **never fabricates artificial times** (such as `00:00:00`).
- The `timestamp_precision` field is flagged as `DATE_ONLY`.
- When constructing features, all events within the admission day interval $[t_{\text{admit}}, t_{\text{discharge}}]$ are grouped into an episodic aggregate bag, preserving interval semantics rather than false microsecond precision.

### 3.2 Delayed Documentation & Out-of-Order Logging
In hospital EHRs, a nurse may administer an emergency insulin injection at 14:10 but log the event into the workstation at 16:30.
- **Rule**:
  - `event_time` is set to `14:10:00` (biological occurrence).
  - `recorded_time` is set to `16:30:00` (system entry).
  - For retrospective epidemiological analysis, `event_time` is used. For prospective real-time alerting systems, the model is strictly forbidden from knowing the injection occurred before `16:30:00` if evaluating an index point $t_0 \in [14:10, 16:30)$.

### 3.3 Conflicting Source Records
If two source systems log discordant values for the same analyte at the same timestamp (e.g. a point-of-care capillary strip reporting 145 mg/dL and a central laboratory reporting 162 mg/dL):
- **Conflict Policy**: Both records are retained as distinct `EventBase` instances with their respective `event_source` (`POINT_OF_CARE_STRIP` vs `HOSPITAL_LAB_EHR`).
- Neither record is silently discarded. Downstream models receive both channels, mirroring genuine clinical practice where clinicians evaluate both bedside strips and laboratory panels.

---

## 4. Columnar Storage & Parquet Partitioning Architecture

For scalable analytical performance and seamless integration with deep learning data loaders:

```
DATA STORAGE LAYOUT (data/canonical/):
data/canonical/
├── track_a_cgm/
│   ├── cohort=shanghai_t1dm/
│   │   ├── patient=MIND-PAT-1001/
│   │   │   └── telemetry.parquet
│   │   └── ...
│   └── cohort=shanghai_t2dm/
│       └── ...
└── track_b_inpatient/
    ├── encounters/
    │   └── encounters.parquet
    ├── clinical_observations/
    │   └── observations.parquet
    └── medication_events/
        └── medications.parquet
```

### Technical Benefits of Parquet Columnar Storage
1. **Snappy / Zstandard Compression**: Achieves $>70\%$ compression ratios over raw Excel/CSV formats.
2. **Column Projection**: Deep neural networks training strictly on `glucose_canonical_value` and `rate_of_change` can load only those columns directly into RAM, bypassing text headers.
3. **Partition Pruning**: Queries for a specific patient or cohort read only the relevant partition directory, eliminating global full-table scans.
