# P10: Timestamp Normalization & Temporal Standardization

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Principal Biomedical Data Engineer & Clinical Informatics Specialist  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Temporal alignment across clinical datasets is fraught with latent hazards: timezone ambiguity, daylight saving transitions, episodic date-only encodings, and disparate sampling grids. This document formalizes the canonical timestamp normalization architecture implemented in [`TimestampNormalizer`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalize_timestamps.py), governing all raw-to-canonical ingestion pathways in MIND-DM.

---

## 2. Canonical Temporal Representation

All timestamps in MIND-DM canonical event stores are standardized according to the following invariants:

1. **Standardized Format**: ISO 8601 extended format (`YYYY-MM-DDTHH:MM:SS`) coupled with an explicit `timezone_information` string and an enumerated `timestamp_precision` descriptor.
2. **Strict Non-Conversion of Naive Timestamps**: Timezone-naive timestamps originating from clinical hardware (e.g., Shanghai Abbott FreeStyle Libre) are **never** arbitrarily cast to UTC. Doing so introduces artificial offsets (e.g., UTC+8 vs UTC shifts) that corrupt circadian pattern detection and postprandial alignment. Naive timestamps are tagged with the verified hospital site timezone (`Asia/Shanghai`) and retained in local clock time.
3. **Episodic and Date-Only Records**: Inpatient encounters without clock-time records (such as UCI 130 10-year diabetes data) are assigned `DATE_ONLY` precision. Clock time defaults strictly to `00:00:00` with explicit precision labeling; the system **never invents or interpolates** admission/discharge clock times.

```mermaid
flowchart TD
    RawTime[Raw Timestamp Input] --> DetectType{Input Type}
    DetectType -->|Native Datetime| CheckPrecision[Determine Minute vs Second Precision]
    DetectType -->|Native Date| DateOnly[Assign DATE_ONLY Precision at 00:00:00]
    DetectType -->|ISO String| ParseISO[ISO 8601 Normalization]
    DetectType -->|Epoch Integer| EpochToUTC[Parse UTC Unix Epoch]
    DetectType -->|Unresolvable| Quarantine[Route to Quarantine Registry]
    
    CheckPrecision --> AttachTZ[Attach Verified Hospital Timezone]
    DateOnly --> AttachTZ
    ParseISO --> AttachTZ
    EpochToUTC --> AttachTZ
    
    AttachTZ --> CanonicalOutput[Canonical Event Record]
```

---

## 3. Timestamp Precision Hierarchy

The [`TimestampPrecision`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/canonical_schemas.py#L20-L29) contract enforces explicit resolution tracking:

| Precision Level | Enumeration | Description | Primary Cohort Application |
| :--- | :--- | :--- | :--- |
| **Exact Sub-Second/Second** | `EXACT_TIMESTAMP` | Millisecond or second resolution ($\pm 1\text{ s}$) | Continuous ICU telemetry, Unix epochs |
| **Minute Precision** | `MINUTE_ONLY` | Nominal 15-minute CGM sensor intervals | Track A Shanghai T1D & T2D CGM Telemetry |
| **Hour Precision** | `HOUR_ONLY` | Hourly medication or vital log | Clinical nursing medication rounds |
| **Date Precision** | `DATE_ONLY` | Calendar day ($YYYY-MM-DD$) | Track B UCI 130 Inpatient Encounters |
| **Month Precision** | `MONTH_ONLY` | Calendar month ($YYYY-MM$) | Longitudinal registry checkups |
| **Year Precision** | `YEAR_ONLY` | Calendar year ($YYYY$) | De-identified epidemiological surveys |
| **Undetermined** | `UNKNOWN` | Unresolvable temporal record | Quarantined records pending audit |

---

## 4. Track-Specific Temporal Specifications

### 4.1 Track A: Shanghai CGM Telemetry (`SHANGHAI_T1DM` & `SHANGHAI_T2DM`)
- **Source Format**: Native Excel timestamps (`YYYY-MM-DD HH:MM:SS`) on a nominal 15-minute grid.
- **Assigned Timezone**: `Asia/Shanghai` (UTC+08:00, China Standard Time, no DST transitions).
- **Sampling Interval**: $15.0 \pm 0.5$ minutes.
- **Normalization Rule**: Native datetimes preserved; precision marked as `MINUTE_ONLY` where seconds are zero.
- **Rate of Change Temporal Base**: $\Delta t = (t_i - t_{i-1})$ in fractional minutes; gaps $> 60\text{ min}$ suppress derivative calculation to prevent spurious interpolation across sensor changeovers or dropouts.

### 4.2 Track B: UCI 130 Hospital Encounters (`UCI_130_US_HOSPITALS`)
- **Source Format**: De-identified hospital admission records spanning 1999–2008. Encounter duration is encoded as `time_in_hospital` (integer days between 1 and 14).
- **Assigned Timezone**: `America/New_York` (representative Eastern US health system network).
- **Assigned Precision**: `DATE_ONLY`.
- **Normalization Rule**: Encounters anchored to date sequences with admit and discharge times reflecting exact integer day offsets. Preserves temporal ordering across repeated patient admissions.

---

## 5. Verification and Quality Audit

Timestamp normalization has been audited and validated through automated unit tests in [`test_timestamp_normalization.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/data_engineering/test_timestamp_normalization.py):
- Native Python `datetime` and `date` normalization: **PASSED**
- ISO 8601 string parsing with slash-hyphen reconciliation: **PASSED**
- Unix epoch extraction: **PASSED**
- Graceful missing timestamp handling (`None`, empty strings): **PASSED**
- Unresolvable format isolation without crash: **PASSED**
