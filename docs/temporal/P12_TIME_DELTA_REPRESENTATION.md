# P12: Time-Delta Representation & Computational Specifications
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Time-Series ML Engineer & Biomedical Data Architect*

---

## 1. Time-Delta Mathematical Definitions

In the MIND-DM temporal framework, time intervals are explicit multidimensional signals. We define two canonical types of elapsed time:

### 1.1. Consecutive Step Elapsed Time ($\Delta t^{\text{step}}$)
The physical duration elapsed between consecutive recorded events in a patient's trajectory:
$$\Delta t_i^{\text{step}} = \begin{cases} 
0.0 & \text{if } i = 0 \\
\max(0.0, \, t_i - t_{i-1}) & \text{if } i > 0 
\end{cases}$$

This represents global sampling cadence and is utilized by autoregressive and recurrent continuous-time layers.

### 1.2. Variable-Specific Elapsed Time ($\Delta t_v^{\text{var}}$)
In multivariate asynchronous clinical streams, variable $v \in \{1, \dots, V\}$ is observed only at a subset of timesteps $\mathcal{T}_v \subseteq \mathcal{T}$. For any observation step $i$:
$$\Delta t_{i, v}^{\text{var}} = \begin{cases}
0.0 & \text{if } i = \min(\mathcal{T}_v) \text{ (first observation)} \\
t_i - \max \{ t_j \in \mathcal{T}_v \mid j < i \} & \text{if } \exists j < i \text{ with } m_{j, v} = 1 \\
\text{undefined / sentinel} & \text{if variable } v \text{ has never been observed}
\end{cases}$$

This quantity governs variable-specific exponential decay in GRU-D and informs multi-rate attention layers how stale each clinical feature is.

---

## 2. Invariants & Edge Case Handling

The [`TimeDeltaCalculator`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/time_deltas.py) guarantees the following mathematical invariants:

### 2.1. Non-Negative Elapsed Duration Invariant
$$\forall i, \quad \Delta t_i \ge 0.0$$
Because all input event streams undergo deterministic stable sorting via [`TemporalEventSorter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/event_ordering.py), time is monotonically non-decreasing ($t_i \ge t_{i-1}$). If duplicate microsecond timestamps exist, the difference evaluates to $0.0$. Negative time intervals trigger immediate validation failure.

### 2.2. First Observation Boundary Handling
For the first observation in a sequence or monitoring session ($i=0$):
- $\Delta t_0 = 0.0$
- An auxiliary boolean flag `is_first_observation = True` is emitted to prevent models from conflating $i=0$ with an instantaneous observation.

### 2.3. Simultaneous Events ($\Delta t = 0$)
In hospital encounters (Track B), multiple laboratory tests (e.g., HbA1c, Serum Creatinine, Blood Urea Nitrogen) or medications are recorded with the exact same timestamp. The engine:
- Retains all records without synthetic time jittering or data deletion.
- Sets $\Delta t = 0.0$ for subsequent events within the simultaneous bundle.
- Employs secondary tie-breaking (`event_id` or `code_system`) to establish deterministic serialization for autoregressive architectures.

---

## 3. Unit Standardization & Transformations

### 3.1. Floating-Point Precision Conversions
All temporal intervals are stored and converted using standard SI second divisors:
$$\Delta t_{\text{unit}} = \frac{(t_i - t_{i-1})_{\text{seconds}}}{\text{Divisor}(\text{unit})}$$

| Unit | Divisor (Seconds) | Primary Application |
| :--- | :--- | :--- |
| **Seconds (`s`)** | $1.0$ | High-frequency biosensor raw streams |
| **Minutes (`min`)** | $60.0$ | Track A Continuous Glucose Monitoring (CGM) |
| **Hours (`h`)** | $3600.0$ | Session boundary detection, lookback horizon indexing |
| **Days (`d`)** | $86400.0$ | Track B Inpatient Length of Stay (LOS), readmission windows |

### 3.2. Logarithmic Normalization ($\log(1 + \Delta t)$)
Elapsed intervals in clinical data span up to four orders of magnitude (from 15 minutes to 14 days). Directly feeding unnormalized intervals $\Delta t \in [0, 20160]$ into neural network linear layers leads to gradient instability and vanishing activations.

The engine computes the stable natural logarithm transform:
$$\phi_{\Delta}(\Delta t) = \log(1.0 + \Delta t)$$

Properties of $\phi_{\Delta}$:
- $\phi_{\Delta}(0.0) = \log(1.0) = 0.0$ (preserves the zero boundary).
- Monotonically increasing for all $\Delta t \ge 0$.
- Compresses wide dynamic ranges: $\Delta t = 15\text{ min} \to 2.77$; $\Delta t = 1440\text{ min (24h)} \to 7.27$; $\Delta t = 20160\text{ min (14d)} \to 9.91$.
- Completely eliminates gradient explosion when passed to multi-layer perceptrons or Transformer projection heads.
