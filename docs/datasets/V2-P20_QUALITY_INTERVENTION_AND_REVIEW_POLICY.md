# MIND-DM: Quality Intervention, Extreme Value Preservation & Anomaly Policy
## Stage V2-P20 — Data Platform Pipeline Closure Report

**Document Identifier:** `MIND-SPEC-P20-POL-001`  
**Security Classification:** Restricted / Internal Healthcare Engineering  
**Regulatory Alignment:** US FDA 520(o) Non-Device CDS, CDSCO Medical Device Rules 2017, ISO 27799  
**Status:** Canonical & Approved  

---

## 1. Executive Summary & Raw Data Preservation Invariant

A catastrophic failure mode in commercial ML pipelines is applying statistical outlier filters (e.g., clipping at $3\sigma$ or Tukey's $1.5 \times \text{IQR}$) to biomedical time-series. In severe uncontrolled Type 2 Diabetes, a blood glucose reading of $420\text{ mg/dL}$ or an $\text{HbA1c}$ of $14.5\%$ is not electronic noise—it represents acute, life-threatening clinical pathology.

**The Golden Preservation Rule:**
> **Raw clinical measurements are immutable.** No data quality filter, imputation algorithm, or statistical detector is permitted to clip, smooth, overwrite, or delete observed clinical measurements solely because they lie in the extreme tails of an empirical distribution.

---

## 2. Physiological Extremes vs. Biological Impossibilities

MIND-DM rigorously distinguishes between two categories of extreme measurements:

| Category | Definition | Numerical Bounds | Example | Pipeline Behavior |
|:---|:---|:---:|:---|:---|
| **Category A: True Physiological Extremes** | Plausible clinical values representing acute decompensation, poor glycemic control, or severe hypoglycemia. | $40 \le \text{Glu} \le 600\text{ mg/dL}$<br/>$4.0 \le \text{HbA1c} \le 18.0\%$ | Glucose $= 450\text{ mg/dL}$<br/>$\text{HbA1c} = 14.2\%$ | **Preserve verbatim.** Value committed to canonical store. Flagged as `EXTREME_PHYSIOLOGICAL_RANGE` for clinician visibility. |
| **Category B: Unphysiological Impossibilities** | Values outside human biological survival boundaries indicating sample mix-up or electrical sensor short-circuit. | $\text{Glu} < 10$ or $> 1500\text{ mg/dL}$<br/>$\text{HbA1c} < 3.0$ or $> 25.0\%$ | Glucose $= 1800\text{ mg/dL}$<br/>$\text{HbA1c} = 99.0\%$ | **Route to Quarantine.** Value rejected from canonical store with reason `PHYSIOLOGICAL_OUT_OF_BOUNDS`. |

---

## 3. Pressure-Induced Sensor Attenuation (PISA) Detection

Transcutaneous Continuous Glucose Monitors (CGM) are susceptible to mechanical nocturnal compression:
- When a sleeping patient lies on the arm bearing the sensor, local subcutaneous microvascular perfusion is temporarily compressed.
- This creates an artificial, precipitous plunge in interstitial glucose readings that does not reflect true systemic capillary blood glucose.
- As soon as the patient rolls over, local perfusion restores and interstitial glucose rebounds rapidly.

### 3.1 PISA Detection Algorithm
MIND-DM identifies PISA candidate episodes using the following criteria:
1. **Circadian Window:** Epoch occurs between $23:00$ and $06:00$ local time.
2. **Precipitous Rate of Drop:** Initial rate of change $dG/dt \le -2.0\text{ mg/dL/min}$.
3. **Rapid Rebound:** Followed by a sharp recovery rate $dG/dt \ge +1.8\text{ mg/dL/min}$ within 30 to 90 minutes.
4. **Absence of Pharmacotherapy:** No concurrent prandial bolus or rapid insulin documented.

**Non-Destructive Action:** The candidate episode is enrolled in the `AnomalyReviewQueue` with status `PISA_COMPRESSION_CANDIDATE`. **The raw glucose values are NOT altered**. Clinicians reviewing nocturnal hypoglycemia alerts are presented with an explanatory tooltip highlighting potential compression artifact.

---

## 4. Clinician Anomaly Review Queue Protocol

```mermaid
sequenceDiagram
    participant S as CGM / Ingestion Stream
    participant Q as Quality Engine
    participant R as Anomaly Review Queue
    participant C as Attending Clinician / RMP

    S->>Q: Ingest Raw Glucose Epochs
    Q->>Q: Evaluate PISA Heuristic & Extremes
    alt Suspect Artifact Detected
        Q->>R: Enqueue AnomalyRecord (Raw Value Unaltered)
        R->>C: Display Flag in Clinician Review Queue
        C->>R: Adjudicate (CONFIRMED_ARTIFACT / TRUE_CLINICAL_EVENT)
        R->>R: Store Adjudication Audit Metadata
    else Clean Telemetry
        Q->>S: Commit to Canonical Time-Series
    end
```

### 4.1 Adjudication Standards
1. **Audit Logging:** Every adjudication requires a clinician ID, timestamp, decision token, and clinical rationale.
2. **Preservation of Audit History:** Adjudications are immutable append-only events.
