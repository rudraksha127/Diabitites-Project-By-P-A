# MIND-DM: Track A — CGM Time-Series Intelligence Mapping
## Document ID: `P06_TRACK_A_CGM_MAPPING.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Executed & Audited  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md) | [canonical_variable_mapping.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/canonical_variable_mapping.yaml)

---

## 1. Track A Architectural Scope

Track A focuses on continuous time-series intelligence from wearable Continuous Glucose Monitoring (CGM) sensors, targeting:
* **Task A:** Short-term multi-step glucose forecasting ($H \in \{30, 60, 120\}\text{ minutes}$).
* **Task B:** Acute hypoglycemic ($\le 70\text{ mg/dL}$) and hyperglycemic ($> 180\text{ mg/dL}$) event prediction.
* **Research Frontiers:** Missingness robustness, irregular sampling, and sensor compression artefact discrimination.

---

## 2. Acquired CGM Cohort Variable Mapping: Shanghai T1D & T2D

Both `Shanghai_T1DM` and `Shanghai_T2DM` share an identical tabular schema across all 128 participant spreadsheets:

```mermaid
flowchart TD
    subgraph RawSheet["Raw Patient Timeseries Table (11 Columns)"]
        T["Date (Timestamp)"]
        CGM["CGM (mg / dl)"]
        CBG["CBG (mg / dl)"]
        KET["Blood Ketone (mmol / L)"]
        DIET["Dietary intake / 饮食"]
        INS["Insulin dose - s.c. / i.v."]
        PUMP["CSII bolus / basal"]
        OAD["Non-insulin hypoglycemic agents"]
    end

    subgraph CanonicalTrackA["MIND-DM Canonical Track A Schema"]
        C_T["measurement_timestamp (ISO 8601 UTC)"]
        C_CGM["glucose_cgm_interstitial (mg/dL)"]
        C_CBG["glucose_capillary_reference (mg/dL)"]
        C_KET["blood_ketone_concentration (mmol/L)"]
        C_DIET["meal_description_text"]
        C_INS["insulin_dose_subcutaneous / iv (IU)"]
        C_PUMP["insulin_pump_bolus / basal (IU, IU/h)"]
        C_OAD["oral_hypoglycemic_agent"]
    end

    T --> C_T
    CGM --> C_CGM
    CBG --> C_CBG
    KET --> C_KET
    DIET --> C_DIET
    INS --> C_INS
    PUMP --> C_PUMP
    OAD --> C_OAD
```

### 2.1 Detailed Column Alignment Matrix

| Original Source Column | Canonical MIND-DM Field | Data Type | Physical Unit | Expected Granularity | Verification Level |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Date` | `measurement_timestamp` | `datetime` | ISO 8601 | 15-minute discrete epoch | **VERIFIED** |
| `CGM (mg / dl)` | `glucose_cgm_interstitial` | `float` | $\text{mg/dL}$ | 15-minute continuous series | **VERIFIED** |
| `CBG (mg / dl)` | `glucose_capillary_reference` | `float` | $\text{mg/dL}$ | Event-driven fingerstick | **VERIFIED** |
| `Blood Ketone (mmol / L)` | `blood_ketone_concentration` | `float` | $\text{mmol/L}$ | Event-driven blood test | **VERIFIED** |
| `Dietary intake` | `meal_description_text` | `string` | text | Prandial intake event | **VERIFIED** |
| `饮食` | `meal_description_chinese` | `string` | text | Primary prandial log | **VERIFIED** |
| `Insulin dose - s.c.` | `insulin_dose_subcutaneous` | `float` | $\text{IU}$ | Subcutaneous injection | **VERIFIED** |
| `Non-insulin hypoglycemic agents`| `oral_hypoglycemic_agent` | `string` | compound | Oral antidiabetic intake | **VERIFIED** |
| `CSII - bolus insulin (Novolin R, IU)` | `insulin_pump_prandial_bolus` | `float` | $\text{IU}$ | Pump meal bolus | **VERIFIED** |
| `CSII - basal insulin (Novolin R, IU / H)` | `insulin_pump_basal_rate` | `float` | $\text{IU/h}$ | Continuous basal rate | **VERIFIED** |
| `Insulin dose - i.v.` | `insulin_dose_intravenous` | `float` | $\text{IU}$ | Inpatient IV infusion | **VERIFIED** |

---

## 3. Representation Format & Sampling Characteristics

1. **Long vs Wide Representation:**
   * Shanghai CGM files are structured in **long-format** (one row per 15-minute timestamp, with multi-modal events—meals, insulins, oral agents—sparse across the timeseries).
2. **Sampling Regularity:**
   * Expected delta: $\Delta t = 15\text{ minutes}$ ($96\text{ readings/day}$).
   * In comparison, modern Abbott FreeStyle Libre 2/3 and Dexcom G6/G7 record at $\Delta t = 5\text{ minutes}$ ($288\text{ readings/day}$).
3. **Missingness Topology:**
   * Missing values appear as blank cells (`None` or empty strings in Excel).
   * Gaps of $> 1\text{ hour}$ occur during sensor warm-up, sensor detachment, or patient non-adherence.
4. **Signal Reliability & Sensor Artefacts:**
   * Flash sensor readings reflect interstitial glucose, which exhibits physiological lag ($5\text{ to }15\text{ min}$) behind venous glucose.
   * Nocturnal sensor compression (Pressure-Induced Sensor Attenuation - PISA) produces steep, transient false hypoglycemic drops when a patient sleeps on the sensor.

---

## 4. Documented CGM Benchmarks (Candidate Alignment)

* **`HUPA_UCM` (Free-Living Multimodal):** Combines 5-minute FreeStyle Libre 2 interstitial glucose with synchronized Fitbit Ionic biometric telemetry (continuous heart rate, step cadence, active calories, sleep stages). Ready for multimodal expansion.
* **`DIATREND` (Wearables & Artefacts):** Pairs 5-minute Dexcom G6 CGM with Empatica E4 medical wristband telemetry (electrodermal activity, skin temperature, 3-axis accelerometer). Designated for nocturnal PISA artefact modeling upon credential approval.
