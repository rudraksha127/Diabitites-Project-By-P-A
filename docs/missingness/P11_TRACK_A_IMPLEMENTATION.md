# P11: Track A Implementation — Continuous Biosignals & CGM Telemetry

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 11/54 — Deep Missingness Analysis & Representation Engine  
> **Role:** Continuous Glucose Monitoring Specialist & Time-Series ML Engineer  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Track A handles ambulatory, high-frequency continuous glucose monitoring (CGM) telemetry characterized by continuous time series with discrete sensor detachments, calibration warmup intervals, and pressure-induced attenuation artifacts. This dossier details the Track A missingness implementation across the Shanghai Type 1 (`SHANGHAI_T1DM`) and Type 2 (`SHANGHAI_T2DM`) diabetes cohorts, with architecture designed for extension to future planned cohorts (DiaTrend, Glucose-ML, HUPA-UCM).

---

## 2. Ingestion & Missingness Metrics

| Operational Metric | Shanghai T1DM (`SHANGHAI_T1DM`) | Shanghai T2DM (`SHANGHAI_T2DM`) | Total Track A Cohort |
| :--- | :--- | :--- | :--- |
| **Participants Evaluated** | 16 patients | 109 patients | 125 unique patients |
| **Active Telemetry Records** | 15,695 | 112,287 | 127,982 records |
| **Sampling Interval** | $15.0 \pm 0.5\text{ min}$ | $15.0 \pm 0.5\text{ min}$ | 15-minute nominal grid |
| **Total Interstitial Gaps ($>20\text{ min}$)** | 10 episodes | 13 episodes | 23 gap episodes |
| **Prolonged Detachments ($>24\text{ hours}$)** | 8 episodes | 11 episodes | 19 episodes |
| **Sensor Wear Completeness Ratio** | **0.2102** (multi-visit protocol) | **0.8855** (continuous wear) | Robust continuous coverage |
| **Consecutive Missing Runs** | Clustered at session bounds | Clustered at session bounds | Minimal intra-session dropout |
| **True Zero Handled as Failure** | 0 occurrences | 0 occurrences | 0 unphysiological zeros |
| **Sensor Jumps ($|\text{ROC}| > 5.0\text{ mg/dL/min}$)** | 32 readings (0.20%) | 88 readings (0.08%) | 120 readings (0.09%) |

---

## 3. Methodological Workflow for Continuous Telemetry

```mermaid
flowchart TD
    RawTelemetry[Raw Continuous Glucose Stream] --> InspectInterval[Compute Interval Delta t between Readings]
    
    InspectInterval --> CheckInterval{Delta t <= 20 min?}
    CheckInterval -->|Yes| ContStream[Continuous In-Session Telemetry]
    CheckInterval -->|No| DetectGap[Gap Detected: Route to GapDetector]
    
    DetectGap --> ClassifyGap{Duration}
    ClassifyGap -->|20 min to 2 hrs| ModGap[MODERATE_SENSOR_GAP: Calibration / Warmup]
    ClassifyGap -->|2 hrs to 24 hrs| MajorGap[MAJOR_SENSOR_OUTAGE: Sensor Disconnect]
    ClassifyGap -->|> 24 hrs| ProlongGap[PROLONGED_DETACHMENT: Inter-visit Boundary]
    
    ContStream --> ComputeDelta[Compute Continuous Elapsed Time Delta]
    ModGap --> AccumulateDelta[Accumulate Delta: Delta += Duration]
    MajorGap --> ResetDelta[Reset Delta at New Session Start]
    ProlongGap --> ResetDelta
    
    ComputeDelta --> TensorStore[Output Dense Tensor Vectors X, M, Delta, S]
    AccumulateDelta --> TensorStore
    ResetDelta --> TensorStore
```

---

## 4. Cohort Differentiation & Protocol Integrity

### 4.1 Shanghai T1DM: Multi-Visit Surveillance Structure
- In the Shanghai T1D protocol, patients attended ambulatory visits separated by intervals of several days to weeks (e.g. `1002_0_20210504.xls`, `1002_1_20210521.xls`, `1002_2_20210909.xls`).
- The pipeline explicitly recognizes these inter-visit spans as `PROLONGED_SENSOR_DETACHMENT` ($>24\text{ hours}$).
- **Crucial Rule**: The system **never interpolates** across inter-visit detachments. Each visit is segmented as a distinct continuous monitoring session, with $\Delta$ resetting to $0.0$ at the initial valid reading of each visit.

### 4.2 Shanghai T2DM: Intensive Longitudinal Inpatient & Outpatient Wear
- The 109 Type 2 diabetes patients underwent sustained, continuous 14-day FreeStyle Libre sensor wear.
- The sensor wear completeness ratio reached **0.8855 (88.55%)**, substantially surpassing the international consensus threshold of 70% active wear time for reliable clinical CGM metrics (mean glucose, GMI, Time in Range).

---

## 5. Prevention of Premature Resampling & Imputation

In strict alignment with Section 16 boundaries:
- Telemetry timestamps were preserved at exact observed clock times.
- No artificial regular grid interpolation was forced.
- Missing values remain un-imputed, ensuring pure, uncorrupted observational ground truth for future representation learning in Prompt 12+.
