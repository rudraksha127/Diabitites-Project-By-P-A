# P12: Multi-Modal Model Input Adapters Specification
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal ML Systems Architect & Temporal Representation Specialist*

---

## 1. Architectural Overview of Representation Formats

Modern temporal machine learning architectures require diverse representation paradigms depending on whether they model continuous dynamical systems, discrete token sequences, or multidimensional irregular tensors. The MIND-DM framework implements four formal representation adapters:

```mermaid
flowchart LR
    A["Raw Canonical Events"] --> B["Representation Adapter Dispatcher"]
    B --> C["Representation A:<br/>Raw Event Stream<br/>(t, v, x)"]
    B --> D["Representation B:<br/>Unified Irregular Tensor<br/>(X, M, Δ, S, Q)"]
    B --> E["Representation C:<br/>Optional Fixed-Grid<br/>(Disabled by default)"]
    B --> F["Representation D:<br/>Asynchronous Clinical Tokens<br/>(Track B Inpatient)"]

    C --> G["Neural Hawkes / Point Processes"]
    D --> H["GRU-D / Neural ODEs / PatchTST"]
    E --> I["Traditional CNN-1D / ResNet (Benchmark only)"]
    F --> J["Med-BERT / BEHRT / Clinical Transformers"]
```

---

## 2. Representation Details & Mathematical Structures

### 2.1. Representation A: Raw Event Stream
For point-process models and event-driven temporal architectures, events are serialized as continuous coordinate tuples:
$$\mathcal{E} = \left[ (t_i, v_i, x_i) \right]_{i=1}^N$$
where:
- $t_i \in \mathbb{R}_{\ge 0}$: Absolute or relative timestamp.
- $v_i \in \{1, \dots, V\}$: Variable or analyte identifier.
- $x_i \in \mathbb{R}$: Observed numerical value.

**Characteristics:** Zero tensor padding, exact timestamp fidelity, native support for arbitrary asynchronous event arrival.

### 2.2. Representation B: Unified Irregular Tensor $(X, M, \Delta, S, Q)$
The primary tensor format for multivariate irregular time series models (implemented in [`MaskedIrregularSequenceBuilder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/irregular_representation.py)):
$$\mathcal{T}_{\text{irregular}} = (X, M, \Delta, S, Q) \in \mathbb{R}^{B \times K \times D}$$

1. **Observed Value Tensor ($X \in \mathbb{R}^{K \times V}$):** Contains recorded continuous values. Unobserved positions are filled with $0.0$ (safe sentinel value) and explicitly masked.
2. **Observation Mask ($M \in \{0, 1\}^{K \times V}$):** Binary indicator where $M_{k, v} = 1$ if variable $v$ was measured at step $k$, and $0$ otherwise.
3. **Consecutive Elapsed Delta ($\Delta \in \mathbb{R}^K$):** Global interval $\Delta_k = t_k - t_{k-1} \ge 0$.
4. **Variable-Specific Delta ($S \in \mathbb{R}^{K \times V}$):** Elapsed interval since variable $v$ was last observed: $S_{k, v} = t_k - t_{\text{last\_observed}(v)}$.
5. **Temporal Feature Matrix ($Q \in \mathbb{R}^{K \times F}$):** Multi-scale continuous temporal encodings:
   $$Q = [\sin(\theta_{\text{tod}}), \, \cos(\theta_{\text{tod}}), \, \sin(\theta_{\text{dow}}), \, \cos(\theta_{\text{dow}}), \, t - t_0, \, \log(1 + \Delta)]$$

### 2.3. Representation C: Optional Fixed-Grid Resampling Adapter
Implemented in [`FixedGridAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/fixed_grid_adapter.py):
- **Default State:** `enabled: false`. Must never be used as default.
- **Grid Cadence:** Regular 15-minute grid bins ($t_g = t_{\text{start}} + g \times 15\text{ min}$).
- **Strict Non-Interpolation Guarantee:** Bins lacking an observation are marked $M_g = 0$ and $X_g = \text{NaN}$. Under no circumstances is forward-filling or spline interpolation applied.
- **Multiple Values Policy:** When multiple sensor packets map into the same 15-minute bin ($t_i, t_j \in [t_g - 7.5\text{m}, t_g + 7.5\text{m}]$), the adapter applies deterministic aggregation (`last` or `mean`) and increments the `multiple_value_collisions` audit counter.

### 2.4. Representation D: Asynchronous Clinical Event Tokens (Track B)
In inpatient encounters (UCI-130), clinical care is governed by discrete medical actions. Telemetry is serialized into semantic clinical tokens with relative day offsets:
$$\mathcal{T}_{\text{token}} = \left[ (\tau_k, \text{TokenType}_k, \text{ConceptCode}_k, \text{Value}_k) \right]_{k=1}^K$$

Example token stream for an encounter:
1. `(tau=0.0d, ENCOUNTER_ADMISSION, "Emergency", LOS=4)`
2. `(tau=0.1d, LABORATORY_OBSERVATION, "glucose_admission", 140.0)`
3. `(tau=0.1d, LABORATORY_OBSERVATION, "A1Cresult", ">8")`
4. `(tau=1.0d, REGIMEN_CHANGE_EVENT, "metformin", "Down")`
5. `(tau=1.0d, REGIMEN_CHANGE_EVENT, "insulin", "Up")`
6. `(tau=4.0d, ENCOUNTER_DISCHARGE, "Home", DischargeStatus=1)`

---

## 3. Model Architecture Compatibility Matrix

| Model Architecture | Required Representation | Primary Benefit | Handling of Missingness |
| :--- | :--- | :--- | :--- |
| **GRU-D (Che et al.)** | Representation B $(X, M, \Delta, S)$ | Exploits variable decay and informativeness | Explicit exponential decay toward mean |
| **Neural ODEs / Latent ODEs** | Representation A or B $(X, M, \Delta)$ | Continuous-time hidden trajectory integration | ODE solver integrates between observed points |
| **PatchTST / Time-MoE** | Representation B $(X, M, Q)$ | Patch-based cross-time attention | Sub-patch masking via $M$ and attention mask |
| **Clinical Transformers (Med-BERT)** | Representation D (Clinical Tokens) | Pretrained masked language modeling on EHR | Special tokens (`[SEP]`, `[PAD]`, `[CLS]`) |
| **Fixed-Grid CNN-1D / ResNet** | Representation C (Grid with mask) | Benchmark comparison with classical models | Requires mask channel concatenation |
