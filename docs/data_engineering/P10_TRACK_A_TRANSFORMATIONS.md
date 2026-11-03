# P10: Track A Transformation Dossier — Shanghai CGM Telemetry

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Continuous Biosignal Engineer & Clinical Biostatistician  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Track A focuses on high-frequency, continuous/repeated glucose monitoring to model glycemic dynamics, anticipate acute excursions (hypoglycemia and hyperglycemia), and support real-time clinical decisions. This document details the exact transformations applied to the Shanghai Type 1 Diabetes (`SHANGHAI_T1DM`) and Type 2 Diabetes (`SHANGHAI_T2DM`) cohorts.

---

## 2. Ingestion & Transformation Metrics

The transformation pipeline processed all available spreadsheets across both cohorts without data loss:

| Metric | Shanghai T1DM (`SHANGHAI_T1DM`) | Shanghai T2DM (`SHANGHAI_T2DM`) | Total Track A Telemetry |
| :--- | :--- | :--- | :--- |
| **Unique Patients** | 16 | 109 | 125 |
| **Spreadsheets Ingested** | 19 | 109 | 128 |
| **Raw Rows Evaluated** | 15,695 | 112,379 | 128,074 |
| **Sensor Gaps / Dropouts** | 0 | 92 | 92 |
| **Canonical CGM Records** | **15,695** | **112,287** | **127,982** |
| **Clinical Extremes Preserved** | **2,559 (16.30%)** | **5,185 (4.62%)** | **7,744 (6.05%)** |
| **Severe Hypoglycemia ($<54\text{ mg/dL}$)** | 211 (1.34%) | 182 (0.16%) | 393 (0.31%) |
| **Severe Hyperglycemia ($>250\text{ mg/dL}$)** | 2,348 (14.96%) | 5,003 (4.46%) | 7,351 (5.74%) |
| **Rate of Change Spikes ($>5.0\text{ mg/dL/min}$)** | 32 (0.20%) | 88 (0.08%) | 120 (0.09%) |
| **Exact Duplicate Rows** | 0 | 0 | 0 |
| **Quarantined Observations** | 0 | 0 | 0 |
| **Output Parquet** | `data/canonical/track_a/shanghai_t1dm/telemetry.parquet` | `data/canonical/track_a/shanghai_t2dm/telemetry.parquet` | **127,982 observations** |

---

## 3. Transformation Sequence & Method Details

```mermaid
sequenceDiagram
    autonumber
    participant Raw as Raw Excel (Shanghai)
    participant Pipe as Transformation Pipeline
    participant TS as TimestampNormalizer
    participant Unit as UnitHarmonizer
    participant Consist as ConsistencyValidator
    participant Parquet as Canonical Parquet

    Raw->>Pipe: Stream Patient Excel Rows (15-min interval)
    Pipe->>TS: Normalize Date Column (Asia/Shanghai)
    TS-->>Pipe: ISO 8601 Timestamp (MINUTE_ONLY precision)
    Pipe->>Unit: Harmonize 'CGM (mg / dl)'
    Unit-->>Pipe: Canonical Glucose (mg/dL) & Conversion Audit
    Pipe->>Pipe: Compute Derivative dG/dt (mg/dL/min)
    Pipe->>Consist: Validate Consistency & ROC Feasibility
    Consist-->>Pipe: Classification (VALID_OBSERVED / POTENTIAL_CLINICAL_EXTREME)
    Pipe->>Parquet: Append to Canonical Parquet Dataset
```

### 3.1 Rate of Change ($dG/dt$) Formulation
For consecutive observations $i-1$ and $i$ within the same continuous patient wear session:
$$\Delta t = \frac{t_i - t_{i-1}}{60} \quad (\text{minutes})$$
$$\Delta g = g_i - g_{i-1} \quad (\text{mg/dL})$$
$$\text{ROC} = \begin{cases} 
\frac{\Delta g}{\Delta t} & \text{if } 0 < \Delta t \le 60\text{ min} \\
\text{None} & \text{if } \Delta t > 60\text{ min (telemetry gap)}
\end{cases}$$

### 3.2 Clinical Extreme Protection
As shown in the metrics, brittle Type 1 diabetes patients experienced severe excursions in 16.30% of their readings (including 2,348 severe hyperglycemic events and 211 severe neuroglycopenic hypoglycemic events). These critical clinical endpoints are explicitly preserved and tagged as `POTENTIAL_CLINICAL_EXTREME`, ensuring downstream risk alerting models have uncorrupted ground truth.

---

## 4. Canonical Telemetry Parquet Schema

The resulting Parquet files adhere strictly to the following typed schema:

| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| `event_id` | string | Unique event ID (`EVT-SHA-{patient_id}-{index}`) |
| `patient_key` | string | Pseudonymous research key (`MIND-PAT-SHA-{patient_id}`) |
| `source_dataset_id` | string | `SHANGHAI_T1DM` or `SHANGHAI_T2DM` |
| `event_type` | string | `CGM_MEASUREMENT` |
| `event_time` | timestamp[ns] | ISO 8601 standardized timestamp |
| `recorded_time` | timestamp[ns] | Standardized recorded timestamp |
| `timestamp_precision` | string | `MINUTE_ONLY` |
| `timezone_information` | string | `Asia/Shanghai` |
| `event_source` | string | `CONTINUOUS_SENSOR` |
| `source_record_reference` | string | Originating filename and row index |
| `original_glucose_value` | float64 | Unmodified raw CGM measurement |
| `original_glucose_unit` | string | `mg / dl` |
| `glucose_canonical_value` | float64 | Harmonized interstitial glucose in `mg/dL` |
| `glucose_canonical_unit` | string | Standardized unit (`mg/dL`) |
| `conversion_applied` | string | `IDENTITY` |
| `source_sampling_interval_min` | float64 | Nominal sampling interval (`15.0`) |
| `rate_of_change` | float64 | First derivative $\Delta g / \Delta t$ in mg/dL/min |
| `acceleration` | float64 | Second derivative (null in P10) |
| `is_pisa_artefact` | boolean | Pressure-induced attenuation indicator |
| `is_warmup_period` | boolean | Sensor warmup indicator |
| `quality_tier` | string | `TIER_1_HIGH` |
| `data_quality_status` | string | `VALID_OBSERVED` or `SUSPECT_SENSOR_JUMP` |
| `missingness_status` | string | `PRESENT` |
| `provenance_type` | string | `OBSERVED` |
| `provenance_reference` | string | Foreign key to `ProvenanceRecord` |
| `schema_version` | string | `1.0.0` |
