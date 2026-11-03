# P11: Mathematical Missingness Theory & Conceptual Framework

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 11/54 — Deep Missingness Analysis & Representation Engine  
> **Role:** Principal Biomedical AI Research Scientist & Missing-Data Methodology Specialist  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

In longitudinal health informatics and continuous physiological monitoring, the assumption that missing data is an ignorable nuisance is fundamentally flawed. Missingness is not a single binary phenomenon; it reflects a composite of hardware dropouts, behavioral non-adherence, clinical decision-making, and structural study protocols.

This document formalizes the mathematical foundation of the MIND-DM missingness representation engine, establishing rigorous definitions for observation indicators $M(i, t, d)$, fine-grained state representations $S(i, t, d)$, continuous elapsed times $\Delta(i, t, d)$, and Rubin's missingness taxonomy adapted for irregular clinical time series.

---

## 2. Formal Observation Indicator & State Space

Let a longitudinal patient record be represented as a multivariate temporal sequence. For patient $i \in \{1, \dots, N\}$, clinical variable $d \in \{1, \dots, D\}$, and observation timestamp $t \in \mathcal{T}_i$:

### 2.1 The Binary Observation Indicator $M(i, t, d)$
We define the binary observation indicator as:
$$M(i, t, d) = \begin{cases} 
1 & \text{if a valid, physiologically plausible measurement of variable } d \text{ is observed at time } t \\
0 & \text{if the measurement is absent, unmeasured, or invalidated}
\end{cases}$$

### 2.2 The Fine-Grained Missingness State $S(i, t, d)$
Collapsing all missing states into $M(i, t, d) = 0$ destroys clinically vital information. The system maintains an aligned categorical state variable $S(i, t, d) \in \mathcal{S}$ mapped to the 10-tier [`MissingnessTypology`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/canonical_schemas.py#L59-L71):

$$\mathcal{S} = \begin{cases}
\text{PRESENT} & (S = 1, M = 1) \\
\text{NOT\_MEASURED} & (S = 2, M = 0) \quad \text{Physician did not order diagnostic assay} \\
\text{NOT\_RECORDED} & (S = 3, M = 0) \quad \text{Omitted during EHR data entry} \\
\text{UNKNOWN} & (S = 4, M = 0) \quad \text{Ambiguous or unmapped source code} \\
\text{NOT\_APPLICABLE} & (S = 5, M = 0) \quad \text{Logically irrelevant for patient context} \\
\text{STRUCTURALLY\_UNAVAILABLE} & (S = 6, M = 0) \quad \text{Feature absent in originating dataset schema} \\
\text{RESTRICTED} & (S = 7, M = 0) \quad \text{Suppressed due to governance / privacy} \\
\text{SENSOR\_GAP} & (S = 8, M = 0) \quad \text{Interstitial telemetry dropout} \\
\text{SOURCE\_FAILURE} & (S = 9, M = 0) \quad \text{Hardware fault or electrochemical saturation} \\
\text{UNVERIFIED} & (S = 10, M = 0) \quad \text{Pending cryptographic audit}
\end{cases}$$

```mermaid
flowchart TD
    ObsEvent[Clinical Time Point (i, t, d)] --> CheckValid{Valid Reading Present?}
    CheckValid -->|Yes| SetM1[M = 1: Observed]
    SetM1 --> SetSPresent[S = PRESENT]
    
    CheckValid -->|No| SetM0[M = 0: Absent]
    SetM0 --> ClassifyState{Underlying Reason}
    ClassifyState -->|Doctor Did Not Order| SetNotMeasured[S = NOT_MEASURED]
    ClassifyState -->|Sensor Interruption| SetSensorGap[S = SENSOR_GAP]
    ClassifyState -->|Hardware Defect| SetSourceFailure[S = SOURCE_FAILURE]
    ClassifyState -->|Omitted in EHR| SetNotRecorded[S = NOT_RECORDED]
    ClassifyState -->|Feature Not in Study| SetStructUnavail[S = STRUCTURALLY_UNAVAILABLE]
```

---

## 3. Elapsed Time Since Last Valid Observation $\Delta(i, t, d)$

To equip downstream temporal machine learning models (e.g. GRU-D, BRITS, Neural ODEs) with continuous awareness of decaying information, we define the elapsed time $\Delta(i, t, d)$ as:

$$\Delta(i, t_k, d) = \begin{cases}
0.0 & \text{if } k = 0 \text{ (first observation index for patient } i) \\
t_k - t_{\text{prev\_valid}}(i, d) & \text{if } \exists \, t^* < t_k \text{ such that } M(i, t^*, d) = 1 \\
t_k - t_0 & \text{if no valid observation has yet occurred (cold start)}
\end{cases}$$

### Boundary Conditions & Invariants:
1. **Non-Negativity**: $\Delta(i, t, d) \ge 0.0$ strictly for all monotonically increasing chronological timestamps.
2. **Concurrent Observations**: If two records occur at identical timestamps $t_a = t_b$, $\Delta(i, t_b, d) = 0.0$.
3. **Decay Accumulation**: For consecutive missing points $t_1, t_2, t_3$ with $M = 0$, $\Delta$ strictly increases:
   $$\Delta(i, t_1, d) < \Delta(i, t_2, d) < \Delta(i, t_3, d)$$
4. **Zero-Observed Independence**: A valid observation of zero (e.g. blood ketone $0.0\text{ mmol/L}$) resets $\Delta$ to $0.0$ at subsequent step, preserving clinical truth without confounding true zero with missingness.

---

## 4. Rubin's Missingness Taxonomy in Longitudinal Diabetology

We adapt Donald Rubin's foundational missing-data theory to continuous and episodic diabetes streams:

Let $Y = (Y_{\text{obs}}, Y_{\text{mis}})$ denote the complete data matrix, and $R = 1 - M$ denote the missingness indicator matrix.

### 4.1 Missing Completely at Random (MCAR)
$$P(R \mid Y_{\text{obs}}, Y_{\text{mis}}, \phi) = P(R \mid \phi)$$
- **Definition**: The probability of missingness is completely independent of both observed clinical history and unobserved true values.
- **Clinical Example**: A wireless packet drop in a Bluetooth CGM transmitter caused by random radio interference while the patient is walking outdoors.

### 4.2 Missing at Random (MAR)
$$P(R \mid Y_{\text{obs}}, Y_{\text{mis}}, \phi) = P(R \mid Y_{\text{obs}}, \phi)$$
- **Definition**: Missingness depends systematically on observable clinical characteristics, but conditional on $Y_{\text{obs}}$, is independent of the unobserved value $Y_{\text{mis}}$.
- **Clinical Example**: Inpatient HbA1c ordering is twice as frequent in patients admitted via emergency departments compared to elective orthopedic admissions ($19.20\%$ vs $10.24\%$, as proven empirically in Prompt 11). Once admission type and acute severity are conditioned on, missingness is conditionally ignorable.

### 4.3 Missing Not at Random (MNAR)
$$P(R \mid Y_{\text{obs}}, Y_{\text{mis}}, \phi) \neq P(R \mid Y_{\text{obs}}, \phi)$$
- **Definition**: Missingness depends directly on the unobserved value itself, even after controlling for all observed covariates.
- **Clinical Example**: Pressure-induced sensor attenuation (PISA) occurs during nocturnal sleep when a patient lies directly on their CGM sensor. The resulting interstitial ischemia produces severe unmeasured local glucose drops or sensor cutoffs directly caused by the hypoglycemia event itself.
