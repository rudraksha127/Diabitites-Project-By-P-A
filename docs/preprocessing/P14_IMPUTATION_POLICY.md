# MIND-DM — Prompt 14: Non-Destructive Imputation Policy Specification

## 1. Philosophical & Methodological Grounding

A fundamental tenet of the MIND-DM research program is that **missing clinical data represents a primary biological signal, not an engineering flaw to be obliterated**. 

In ambulatory CGM and episodic EHR systems, the timing and frequency of clinical observations correlate directly with patient health status, compliance, symptom exacerbation, or sensor adhesion failure. Naive synthetic imputation replaces genuine clinical uncertainty with fabricated determinism.

---

## 2. Policy Invariants & Default Standard

### Invariant 1: Native Missingness is the Default Benchmark
By default across all MIND-DM pipelines, **no synthetic values are imputed into raw or canonical observations**. Missing measurements are preserved as `NaN` or unobserved sentinel representations accompanied by explicit binary observation masks ($M$) and decay deltas ($\Delta$).

### Invariant 2: Non-Destructive Isolation of Imputation Experiments
When downstream baseline models require dense input matrices (e.g. standard LSTMs that do not support NaNs), imputation is executed **strictly downstream in the model adapter**, and:
1. Original un-imputed values remain intact.
2. A companion boolean mask (`was_imputed_mask`) is emitted alongside every filled series.
3. Every imputation strategy must be audited against the primary non-imputed GRU-D baseline.

---

## 3. Imputation Strategy Registry & Parameter Bounds

As codified in [`ImputationStrategy`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/imputation/registry.py):

| Strategy ID | Method Name | Eligible Gaps | Temporal Constraint | Known Clinical Risk |
| :--- | :--- | :--- | :--- | :--- |
| `NONE` *(Default)* | Native Observation Masking | All gaps | None (Causal) | Requires missingness-aware model architectures (GRU-D, Transformer) |
| `FORWARD_FILL` | Last Observation Carried Forward (LOCF) | $\le 2$ steps ($\le 30$ min) | Strictly causal ($t \le t_0$) | Masking acute postprandial surges or precipitous hypoglycemic collapses |
| `LINEAR_INTERPOLATION` | Time-Weighted Linear Interpolation | $\le 45$ min | **Retrospective Only** (Look-ahead) | Look-ahead leakage in real-time prediction; assumes constant rate of change |
| `MEDIAN_MEAN` | Training-Set Empirical Median | Isolated tabular | Training Split Only | Severe variance deflation; destroys cross-variable covariance structures |
| `ITERATIVE_MICE` | Chained Equations Imputation | Multi-feature | Fitted on $S_{\text{train}}$ only | Linear parametric misspecification across complex physiological feedback loops |
| `BRITS` | Recurrent Bidirectional Imputation | Continuous CGM | Pre-trained model | High compute overhead; complex error propagation |
| `SAITS` | Self-Attention Imputation | Multi-channel CGM | Pre-trained model | Susceptible to overfitting on smaller clinical cohorts |

---

## 4. Implementation Reference

Baseline imputation algorithms are implemented in [`BaselineImputer`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/imputation/baseline_methods.py). 

Provenance records tracking strategy, parameters, fill percentages, and audit trails are managed via [`ImputationAuditRecord`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/imputation/provenance.py).
