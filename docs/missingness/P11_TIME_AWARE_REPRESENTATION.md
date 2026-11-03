# P11: Time-Aware Missingness Representation & Tensor Encoding Architecture

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 11/54 — Deep Missingness Analysis & Representation Engine  
> **Role:** Lead Machine Learning Engineer & Research Software Architect  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Standard deep learning frameworks assume regular, synchronously sampled tensors without missing values. When applied to real-world clinical time series, naive approaches—such as zero-filling missing entries—introduce catastrophic biases (e.g. confusing zero interstitial glucose with an absent reading).

This document details the multi-dimensional, time-aware representation engine implemented in [`MissingnessRepresentationEngine`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/missingness/representations.py).

---

## 2. The Unified $(X, M, \Delta, Q, S)$ Mathematical Representation

At every clinical time step $t$ for patient $i$ and variable $d$, the representation engine produces a structured 5-tuple:

```mermaid
flowchart TD
    subgraph Clinical Observation Tuple (X, M, Delta, Q, S)
        X["X(i,t,d): Observed Value (Preserved or NaN)"]
        M["M(i,t,d): Binary Indicator {0, 1}"]
        Delta["Delta(i,t,d): Continuous Elapsed Time (minutes/days)"]
        Q["Q(i,t,d): Data Quality Flag (Valid, Jump, PISA)"]
        S["S(i,t,d): Categorical Typology (Present, Not Measured, Gap)"]
    end

    X --> DenseEncoder[Dense Tensor Formulation]
    M --> DenseEncoder
    Delta --> DenseEncoder
    Q --> DenseEncoder
    S --> DenseEncoder
    
    DenseEncoder --> GRUD["Recurrent State Decay: GRU-D / BRITS"]
    DenseEncoder --> PointProcess["Irregular Event Stream: Neural ODEs"]
```

### Component Definitions:
1. **$X(i, t, d)$ — Observed Value**:
   The exact numerical measurement. If $M(i, t, d) = 0$, $X$ is held strictly as `NaN` (or masked placeholder). It is **never replaced with zero** without an explicit decay policy.
2. **$M(i, t, d)$ — Observation Mask**:
   $M \in \{0, 1\}$. Explicitly informs the attention or recurrent unit whether the input $X$ represents an empirical observation or an unobserved step.
3. **$\Delta(i, t, d)$ — Elapsed Time**:
   Continuous duration in real units (minutes for Track A, days for Track B) since the immediately preceding valid measurement ($M = 1$) of that specific variable. Allows models to learn exponential temporal decay:
   $$\gamma_t = \exp\left(-\max(0, W_\gamma \Delta_t + b_\gamma)\right)$$
4. **$Q(i, t, d)$ — Quality Status**:
   Observation reliability descriptor (`VALID_OBSERVED`, `SUSPECT_SENSOR_JUMP`, `SUSPECT_PISA_COMPRESSION`, `SENSOR_WARMUP`).
5. **$S(i, t, d)$ — Missingness State**:
   Categorical state integer ($1$ through $10$) preserving formal clinical missingness semantics.

---

## 3. Dual Architectural Support

### 3.1 Dense Tensor Representation (Recurrent & Transformer Models)
For architectures requiring fixed-grid multidimensional arrays (e.g. GRU-D, BRITS, Temporal Fusion Transformers):
- Shape: $[N, T, D \times 3]$ incorporating concatenated feature slices:
  $$\mathbf{Z}_t = [X_t \odot M_t \,\|\, M_t \,\|\, \Delta_t]$$
- Accommodates missingness natively: recurrent hidden state $\mathbf{h}_{t-1}$ is decayed by $\Delta_t$ toward the empirical cohort mean before combining with $X_t$.

### 3.2 Irregular Event Stream Representation (Neural ODEs & Point Processes)
For continuous-time dynamical models (e.g. Neural Ordinary Differential Equations, Hawkes processes):
- Observations are represented as asynchronous event tuples:
  $$\mathcal{E}_k = \left(t_k, d_k, X_k, Q_k, S_k\right)$$
- Preserves exact irregular timestamps without forcing artificial discretization or grid rounding.

---

## 4. Visual Evidence of Temporal Invariants

Artifacts in [`reports/figures/missingness/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/missingness/):
- **[Figure 4: Elapsed Time Distribution](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/missingness/fig4_elapsed_time_distribution.png)**: Validates that for continuous CGM, $\Delta$ sharply peaks at the nominal 15-minute grid resolution, with an exponential tail reflecting sensor dropouts.
- **[Figure 6: Diurnal Missingness by Time of Day](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/missingness/fig6_missingness_by_time_of_day.png)**: Maps circadian variation in sensor dropouts, validating that missingness is not uniform across the 24-hour cycle.
