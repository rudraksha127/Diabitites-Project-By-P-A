# MIND-DM Data Quality Engineering & Integrity Protocols

This document details the data quality framework, missingness taxonomy, sensor artifact filtering, unit harmonization, and 4-tier timestamp decoupling implemented in the MIND-DM data platform.

---

## 1. Missingness Taxonomy & Representation

MIND-DM enforces explicit missingness representation rather than silent default imputation:

| Missingness Class | Mechanism | Representation | Imputation / Modeling Strategy |
|---|---|---|---|
| **MCAR** (Missing Completely at Random) | Sensor packet drop, transmission jitter | `missingness_status: "MISSING_MCAR"` | Forward fill (LOCF) for short gaps (<60 min); KNN for tabular EHR. |
| **MAR** (Missing at Random) | Lab not ordered due to stable prior history | `missingness_status: "MISSING_MAR"` | Masked indicator feature + Multiple Imputation by Chained Equations (MICE). |
| **MNAR** (Missing Not at Random) | Missing because patient feels well / unmeasured severe state | `missingness_status: "MISSING_MNAR"` | Explicit missingness indicator vector preserved for tree-based splitters. |

### Minimum Data Sufficiency & Abstention Bound (BR-CDS-003)
Algorithmic risk evaluation **abstains** ($P(\text{abstain})=1$) when:
* Patient has fewer than 2 distinct encounters.
* Observation recency exceeds 540 days (18 months; flagged as `STALE`).
* Longitudinal observation span is less than 60 days.
* Baseline HbA1c is absent.

---

## 2. Sensor Artifact Detection (Track A CGM)

Continuous glucose monitors suffer from known physiological and mechanical anomalies:

### 2.1 Pressure-Induced Sensor Attenuation (PISA)
* **Physiological Cause:** Nocturnal compression of interstitial tissue around the sensor needle restricts microvascular perfusion, causing a sharp, artificial drop in interstitial glucose followed by rapid rebound upon pressure release.
* **Detection Rule:**
  $$\frac{\Delta G}{\Delta t} < -3.0\,\text{mg/dL/min} \quad \text{followed within 45 min by} \quad \frac{\Delta G}{\Delta t} > +3.0\,\text{mg/dL/min}$$
* **Platform Action:** Flagged with `is_pisa_artefact = True`. Excluded from short-term excursion modeling to prevent false hypoglycemia alarms.

### 2.2 Sensor Break-In Warmup Period
* **Physiological Cause:** Foreign body reaction and inflammatory interstitial response immediately following subcutaneous needle insertion.
* **Detection Rule:** All readings occurring within the first 12 hours from initial sensor activation.
* **Platform Action:** Flagged with `is_warmup_period = True` and assigned `quality_tier = "BRONZE"`.

---

## 3. Unit Normalization & Biological Bounds

All clinical measurements are converted to canonical SI/UCUM standards upon arrival at the canonical pipeline:

| Measurement | Raw Units Encountered | Canonical Unit | Conversion Factor | Biological Sanity Gate |
|---|---|---|---|---|
| **Blood Glucose** | `mmol/L` | `mg/dL` | $\text{Value} \times 18.0182$ | $10.0 \le G \le 1500.0\,\text{mg/dL}$ |
| **HbA1c** | `mmol/mol` (IFCC) | `%` (NGSP) | $(\text{Value} \times 0.09148) + 2.152$ | $3.0 \le \text{HbA1c} \le 25.0\,\%$ |
| **Serum Creatinine** | `μmol/L` | `mg/dL` | $\text{Value} \div 88.42$ | $0.2 \le \text{Cr} \le 25.0\,\text{mg/dL}$ |
| **Blood Pressure (Systolic)** | `mmHg` | `mmHg` | $1.0$ (Identical) | $40 \le \text{SBP} \le 300\,\text{mmHg}$ |
| **Blood Pressure (Diastolic)** | `mmHg` | `mmHg` | $1.0$ (Identical) | $20 \le \text{DBP} \le 200\,\text{mmHg}$ |

Any observation violating the biological sanity bounds is intercepted, quarantined in `data/quarantine/`, and excluded from inference.

---

## 4. 4-Tier Timestamp Decoupling

Real-world clinical data exhibits substantial lag between biological events and system availability. MIND-DM explicitly stores four distinct timestamps for every observation:

```mermaid
flowchart LR
    T1["Tier 1: Effective Time (Biological event / draw)"] --> T2["Tier 2: Recorded Time (EHR note / assay completion)"]
    T2 --> T3["Tier 3: Received Time (Cloud platform API ingestion)"]
    T3 --> T4["Tier 4: Available Time (Feature store indexed for inference)"]
```

1. **`effective_time`:** The exact physical time when glucose was measured or blood was drawn.
2. **`recorded_time`:** The time when the laboratory analyzer or nurse documented the result in the local EHR.
3. **`received_time`:** The time when the ingestion adapter received the HL7 FHIR payload at the cloud API gateway.
4. **`available_time`:** The time when the feature engineering pipeline normalized and indexed the record into the feature store.

**Data Leakage Invariant:** Machine learning models are evaluated strictly against what was available at $T_4 \le t_{\text{index}}$.
