# MIND-DM: Prediction Window & Temporal Index Protocol (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-004`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Subject:** Formal Specification of Index Timestamps, Lookback Horizons, Forecast Horizons & Anti-Leakage Constraints  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Derives from [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) and [P07_TEMPORAL_COVERAGE_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TEMPORAL_COVERAGE_REPORT.md).

---

## 1. Principles of Temporal Integrity

In clinical time-series and longitudinal machine learning, **temporal data leakage** is the most pervasive cause of failed clinical translation. Models evaluated on leaked features demonstrate artificially superior benchmark performance that instantly collapses in prospective validation.

This protocol enforces four strict temporal invariants across all MIND-DM pipelines:
1. **The Index Timestamp ($t_0$) Invariant**: All input features must be derived strictly from observations timestamped $\le t_0$.
2. **The Target Horizon ($PH$) Separation**: All outcome labels must be evaluated strictly within the prospective window $(t_0, t_0 + PH]$.
3. **No Retroactive Imputation**: Missing values within historical lookback windows must never be imputed using summary statistics or interpolations computed from post-index ($t > t_0$) data.
4. **Disjoint Evaluation**: For multi-encounter patients and continuous sensor streams, split boundaries must respect temporal or patient clusters.

---

## 2. Track A: High-Frequency CGM Time-Series Protocol

```
TRACK A SLIDING TEMPORAL WINDOW:
─────────────────────────────────────────────────────────────────────────────
[---------------- Historical Lookback Window (L) ----------------] |t0 -> [--- PH ---]
   t0 - L (e.g. 24h = 96 steps)                                    t0       t0 + 15m, 30m, 45m, 60m
   Inputs: Interstitial Glucose, Meal Grams, Insulin Units, Time-of-Day     Outputs: G(t0+PH), Alerts
─────────────────────────────────────────────────────────────────────────────
```

### 2.1 Window Configurations

| Parameter | Primary Protocol | Ablation Protocol 1 | Ablation Protocol 2 | Clinical Rationale |
|---|---|---|---|---|
| **Lookback Duration ($L$)** | **24.0 hours** | 4.0 hours | 2.0 hours | Captures complete circadian rhythm, dawn phenomenon, and past meals. |
| **Lookback Steps ($N_L$)** | **96 steps** (15m delta) | 16 steps | 8 steps | Uniform discrete sequence grid. |
| **Forecast Horizons ($PH$)**| **15, 30, 45, 60 minutes**| 15, 30, 45, 60 minutes | 15, 30, 45, 60 minutes | Actionable advance warning windows. |
| **Forecast Steps ($N_{PH}$)**| **1, 2, 3, 4 steps ahead** | 1, 2, 3, 4 steps ahead | 1, 2, 3, 4 steps ahead | Multi-horizon sequence-to-sequence forecasting. |
| **Sliding Window Stride** | **1 step (15 minutes)** | 1 step (15 minutes) | 1 step (15 minutes) | Maximizes continuous sequence training instances. |

### 2.2 Mathematical Target Formulations
At each valid index point $t_0$, the model outputs:
1. **Continuous Forecast (Trajectory)**:
   $$\hat{G}(t_0 + \tau) \quad \text{for } \tau \in \{15, 30, 45, 60\}\text{ minutes}$$
2. **Binary Clinical Alerts**:
   - **Hypoglycemia Event**:
     $$Y_{\text{hypo}}(t_0, PH) = \mathbb{I}\left( \min_{\tau \in (0, PH]} G(t_0 + \tau) < 70\text{ mg/dL} \right)$$
   - **Severe Hypoglycemia Event**:
     $$Y_{\text{severe\_hypo}}(t_0, PH) = \mathbb{I}\left( \min_{\tau \in (0, PH]} G(t_0 + \tau) < 54\text{ mg/dL} \right)$$
   - **Hyperglycemia Event**:
     $$Y_{\text{hyper}}(t_0, PH) = \mathbb{I}\left( \max_{\tau \in (0, PH]} G(t_0 + \tau) > 180\text{ mg/dL} \right)$$
   - **Severe Hyperglycemia Event**:
     $$Y_{\text{severe\_hyper}}(t_0, PH) = \mathbb{I}\left( \max_{\tau \in (0, PH]} G(t_0 + \tau) > 250\text{ mg/dL} \right)$$

### 2.3 Window Usability Rules
- A sliding window $[t_0 - L, t_0]$ is **eligible** if and only if $\ge 90.0\%$ of the 96 expected grid readings are present and valid.
- If an interstitial gap exceeds 30 minutes within the lookback window, linear interpolation is permitted **only within the window $[t_0 - L, t_0]$**; future points $t > t_0$ must never be accessed for interpolation.

---

## 3. Track B: Longitudinal Inpatient Encounter Protocol

```
TRACK B INPATIENT EPISODIC WINDOW:
─────────────────────────────────────────────────────────────────────────────
[-- Prior 12-Month Utilization --] [-- Index Stay (1-14d) --] | Discharge -> [--- 30-Day Readmission ---]
Past Inpatient/ED/Clinic Counts   Labs, Meds, Diagnoses, LOS   t0               Encounter within 30 days (Y=1)
─────────────────────────────────────────────────────────────────────────────
```

### 3.1 Temporal Window Definitions
1. **Index Event ($t_0$)**: The patient discharge timestamp from the acute inpatient hospital encounter.
2. **Inpatient Observation Period ($[t_0 - \text{LOS}, t_0]$)**:
   - Duration: Exactly matches the individual encounter length of stay ($1 \le \text{LOS} \le 14\text{ days}$).
   - Feature Availability Cutoff: All inpatient laboratory panels (mean 43.10 procedures), inpatient medication adjustments (`change == 'Ch'`), diagnostic procedures, and primary/secondary ICD-9 discharge codes are finalized at $t_0$.
3. **Prior Longitudinal History Period ($[t_0 - 365\text{ days}, t_0 - \text{LOS}]$)**:
   - Captures previous system utilization (`number_inpatient`, `number_emergency`, `number_outpatient`).
4. **Prospective Outcome Window ($(t_0, t_0 + 30\text{ days}]$)**:
   - Target assessment period.
   - Primary Label:
     $$Y = \begin{cases} 1 & \text{if subsequent admission occurs within } 30\text{ days of discharge} \\ 0 & \text{if readmitted after } >30\text{ days, or no readmission recorded} \end{cases}$$

### 3.2 Censoring & Biological Impossibility
- Encounters where the patient expired during hospitalization or was transferred to terminal hospice care (`discharge_disposition_id` $\in \{11, 13, 14, 19, 20, 21\}$) are **censored and excluded prior to model evaluation**.
- *Rationale*: A patient who suffers in-hospital mortality has a zero probability of acute 30-day readmission; retaining them inflates true negatives and introduces survivorship bias.

---

## 4. Anti-Leakage Execution Checklist

| Pipeline Stage | Leakage Vulnerability | Enforcement Mechanism |
|---|---|---|
| **Feature Standardization** | Computing global z-scores using future test sets | StandardScalers fitted strictly on training split; applied statelessly to val/test. |
| **CGM Sequence Slicing** | Lookback window borrowing points from $t > t_0$ | Window extraction strictly slices `df[t <= t0][-L:]`. |
| **Multi-Encounter Patients** | Patient $P$ appearing in both train and test splits | Grouped splitting (`GroupKFold` on `patient_nbr`). |
| **Chronological Ordering** | Training on encounter $E_2$ while testing on prior encounter $E_1$ | Enforce temporal index sequencing. |
| **Event Marker Integration** | Meal or insulin dose logged after $t_0$ included in lookback | Strict timestamp filter $\le t_0$. |
