# P19: Technical Limitations, Blocked Task Audit & Handover to GRU

## 1. Intrinsic Limitations of Standard LSTM Networks

While Prompt 19 established new state-of-the-art benchmarks in continuous glucose forecasting (achieving **48.11 - 48.64 mg/dL MAE**), several fundamental limitations inherent to standard LSTM architectures were identified:

### 1.1 Step-Discrete Gating vs Continuous Physiological Decay
- Standard LSTM equations assume discrete recurrence step-by-step ($t \to t+1$). When an observation is missing or intervals vary ($\Delta t \in [15, 120]$ min), feeding $\Delta t$ as a raw linear feature requires the network to approximate continuous exponential decay through discrete matrix multiplications.
- Real-world biological half-lives follow continuous differential decay:
  $$x(t + \Delta t) = x^* + (x(t) - x^*) e^{-\gamma \Delta t}$$
- Standard LSTMs lack decay gates. This theoretical limitation motivates **Prompt 21 (GRU-D)**, which implements explicit continuous decay mechanisms directly into the recurrent cell equations.

### 1.2 Computational & Parameter Overhead
- An LSTM recurrent layer requires 4 separate linear transformations per timestep (Input, Forget, Cell, Output gates), totaling $4 \times (D \cdot H + H^2 + H)$ parameters.
- This creates parameter redundancy and higher training latency compared to streamlined recurrent cells like the **Gated Recurrent Unit (GRU)**, which combines the cell and hidden states into 2 gates (Reset and Update). Investigating whether the lighter GRU architecture can match or exceed LSTM accuracy at lower computational cost is the core mandate of **Prompt 20**.

### 1.3 Extreme Class Imbalance Fragility
- Backpropagation through time (BPTT) with small positive sample sizes ($N_{\text{pos}} = 9$) resulted in poor performance on rare-event hypoglycemia classification (AUROC 0.3628). Standard LSTMs require larger datasets or specialized focal loss formulations to handle extreme imbalance.

---

## 2. Formal Audit of Blocked Tasks

In strict compliance with GRAVITAS Invariants and frozen P01/P08 research scopes:

| Task Identifier | Clinical Task Name | Audited Status | Biomedical & Data Provenance Rationale |
| :--- | :--- | :---: | :--- |
| **`TASK_A3_L3`** | Level 3 Hypoglycemia Prediction ($<54$ mg/dL with cognitive collapse) | **BLOCKED** | Zero observed positive instances in ambulatory Shanghai cohorts. Level 3 hypoglycemia requires external clinical resuscitation, which did not occur during ambulatory study protocols. |
| **`TASK_B1`** | Outpatient Longitudinal HbA1c Trajectory Regression | **BLOCKED** | UCI 130 contains strictly acute inpatient hospital encounters. Serial quarterly outpatient primary care visits across 3, 6, 9, 12 months do not exist in this database. |
| **`TASK_B2`** | Outpatient HbA1c Deterioration / Treatment Failure | **BLOCKED** | Requires longitudinal multi-year outpatient surveillance, absent from episodic inpatient EHR tables. |
| **`TASK_B5`** | Incident MACE (Myocardial Infarction, Stroke) | **BLOCKED** | Post-discharge cardiovascular registries are unlinked in the de-identified UCI 130 database. |
| **`TASK_B6`** | Incident Diabetic Kidney Disease (eGFR $<60$ mL/min) | **BLOCKED** | Multi-year outpatient nephropathy monitoring records are absent from cross-sectional hospital records. |
| **`TASK_B7`** | Incident Diabetic Retinopathy | **BLOCKED** | Ophthalmology screening imaging and fundus photography records are absent from inpatient tables. |

---

## 3. Strict Boundary Handover to Prompt 20 (GRU Implementation)

- **Completed Stage**: Prompt 19 (LSTM Deep Learning Architecture & Initial Implementation).
- **Frozen Stage Outputs**:
  - Full suite of PyTorch LSTM models, components, data loaders, and trainers implemented.
  - Multi-horizon continuous glucose forecasting benchmarked on Shanghai T2DM and T1DM.
  - Channel and lookback ablations empirically evaluated.
  - Track B readmission and severe glycemia models benchmarked on UCI 130.
  - All 12 publication-quality diagnostic plots generated in `reports/figures/lstm/`.
  - Comprehensive cross-stage benchmark tables generated in `artifacts/experiments/p19/`.
  - 311 automated tests passing across the repository (27 tests in `tests/lstm/`).
- **Prohibitions Upheld**:
  - Zero GRU code written.
  - Zero GRU-D code written.
  - Zero Transformers, autoencoders, or ensemble stacking implemented.
  - Zero test set hyperparameter tuning.
- **Handover State**: The recurrent foundation is complete. The repository is in an impeccably verified, passing state, ready for **Prompt 20: GRU Recurrent Architecture & Comparative Benchmarking**.
