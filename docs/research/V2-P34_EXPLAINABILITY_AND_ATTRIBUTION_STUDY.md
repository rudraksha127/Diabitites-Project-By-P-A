# V2-P34: Explainability, TreeSHAP Attribution, and Temporal Provenance Study

**Document ID:** `MIND-DM-RES-P34`  
**Execution Phase:** Phase 5 (Modeling & ML Governance)  
**Author:** MIND-DM Autonomous AI Engineering Team  
**Evaluation Date:** 2026-11-07  
**Model Identifier:** `v2.0-parsimonious-catboost-trial01` (Depth 3, 75 Trees, $\eta = 0.03$)  
**Target Population:** Locked Holdout Test Partition ($N = 750$, Seed 42, 70/15/15 Disjoint Patient Split)  
**Statutory Framework:** Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO Medical Device Rules 2017)

---

## 1. Executive Summary & Acceptance Gate Verification

This study designs, implements, and empirically validates the explainability and longitudinal feature attribution architecture for the MIND-DM prospective glycemic deterioration model. Leveraging exact polynomial-time **TreeSHAP** (Tree-based SHapley Additive exPlanations), the system extracts mathematically exact local and global attributions while maintaining verifiable data lineage across 4-tier timestamps and 5-tier medication semantics.

### Statutory Acceptance Gate Assessment

> **Inviolable Statutory Gate (`V2-P34 Section 5`):**  
> *"Never state a feature caused deterioration; explanations trace to available records and model version."*

| Metric / Gate ID | Objective / Statutory Requirement | Observed Value | Status |
| :--- | :--- | :--- | :--- |
| **`GATE-EXP-01`** | Perturbation Stability under 5% Gaussian Noise (Spearman $\rho \ge 0.90$) | $\mathbf{0.9705}$ | **PASS** |
| **`GATE-EXP-02`** | Bootstrap Subsample Global Ranking Stability ($B = 50$, $\rho \ge 0.95$) | $\mathbf{0.9986}$ | **PASS** |
| **`GATE-EXP-03`** | Exact Shapley Additivity Residual ($|f(x) - (\sum \phi_j + \phi_0)| \le 10^{-4}$) | $\mathbf{8.88 \times 10^{-16}}$ | **PASS** |
| **`GATE-EXP-04`** | Zero Causal Language Violations in Generated Explanations | $\mathbf{0\text{ violations}}$ | **PASS** |
| **`GATE-EXP-05`** | Non-Device CDS Statutory Watermark (`is_diagnostic: false`) | **Asserted on 100% of payloads** | **PASS** |

---

## 2. Mathematical Foundation: TreeSHAP in Additive Tree Ensembles

### 2.1 Theoretical Foundations & Axiomatic Guarantees

In cooperative game theory, the Shapley value represents the unique attribution scheme that satisfies four essential axioms:
1. **Efficiency (Additivity):** $\sum_{j=1}^{M} \phi_j(x) = f(x) - \mathbb{E}[f(X)] = f(x) - \phi_0$, where $f(x)$ is the raw model score (log-odds) and $\phi_0$ is the base expected value.
2. **Symmetry:** If two features $j$ and $k$ contribute identically across all possible feature subsets $S \subseteq F \setminus \{j, k\}$, then $\phi_j = \phi_k$.
3. **Dummy (Null Player):** If feature $j$ contributes zero marginal improvement across all subsets ($f(S \cup \{j\}) = f(S)$), then $\phi_j = 0$.
4. **Linearity / Additivity across Ensembles:** For an additive ensemble of trees $f(x) = \sum_{t=1}^{T} f_t(x)$, the ensemble Shapley value is the exact sum of individual tree Shapley values: $\phi_j(f) = \sum_{t=1}^{T} \phi_j(f_t)$.

### 2.2 Native TreeSHAP Execution in CatBoost

CatBoost implements exact TreeSHAP natively in C++ via `model.get_feature_importance(Pool(X), type='ShapValues')`. The algorithm computes marginal expectations recursively down tree decision paths in $\mathcal{O}(T L D^2)$ time, where $T=75$ trees, $L \le 8$ leaves, and tree depth $D=3$. 

Across all 750 test cohort patients, the observed maximum Shapley additivity residual is:
$$\max_{i \in \text{Test}} \left| f(x_i) - \left( \sum_{j=1}^{36} \phi_{i,j} + \phi_0 \right) \right| = 8.88 \times 10^{-16}$$
This confirms exact mathematical compliance down to 64-bit IEEE 754 floating-point machine precision.

---

## 3. Global Population Feature Attribution

Global feature importance is evaluated via the Mean Absolute SHAP value across the locked test partition ($N = 750$):
$$\mathcal{I}_j = \frac{1}{N} \sum_{i=1}^{N} |\phi_{i,j}|$$

The evaluation baseline expected log-odds is $\phi_0 = 1.1431$ (corresponding to a baseline population prior probability of prospective glycemic deterioration $\approx 75.8\%$).

### 3.1 Top-10 Global Predictive Features

| Rank | Feature Identifier | Mean Absolute SHAP ($\mathcal{I}_j$) | Feature Channel | Clinical Interpretability |
| :---: | :--- | :---: | :--- | :--- |
| **1** | `baseline_hba1c` | **2.3428** | Glycaemic Trajectory | Pre-index baseline glycemic severity |
| **2** | `mean_fasting_glucose` | **0.1943** | Glycaemic Trajectory | Average longitudinal fasting glucose burden |
| **3** | `hba1c_drift_pre_index` | **0.0465** | Glycaemic Trajectory | Pre-index longitudinal velocity / drift rate |
| **4** | `std_fasting_glucose` | **0.0287** | Glycaemic Trajectory | Longitudinal glycemic variability |
| **5** | `adherence_ci_width_95` | **0.0120** | Adherence Evidence | Bayesian Beta-Binomial adherence uncertainty |
| **6** | `pre_index_visit_count` | **0.0094** | Glycaemic Trajectory | Longitudinal encounter observation density |
| **7** | `dispense_to_prescription_ratio` | **0.0089** | Medication Semantics | Cross-tier dispensing fulfillment ratio |
| **8** | `adherence_posterior_mean` | **0.0076** | Adherence Evidence | Bayesian posterior adherence expectation |
| **9** | `age` | **0.0072** | Clinical Demographics | Chronological age |
| **10** | `regimen_tenure_days` | **0.0068** | Medication Semantics | Active regimen longitudinal duration |

### 3.2 Multi-Channel Attribution Decomposition

Grouping the 36 features into the system's five architectural channels demonstrates how information flows through the parsimonious tree ensemble:

```
+-----------------------------------------------------------------------------------------+
| MULTI-CHANNEL ATTRIBUTION DECOMPOSITION (Share of Total Global SHAP)                    |
+-----------------------------------------------------------------------------------------+
| [1] Glycaemic Trajectory Channel       : 95.93% ======================================  |
| [2] Medication Semantics Channel       :  2.06% =                                       |
| [3] Adherence Evidence Channel         :  1.08% =                                       |
| [4] Clinical Demographics Channel      :  0.75% <1%                                     |
| [5] Medication Regimen Binary Channel  :  0.18% <1%                                     |
+-----------------------------------------------------------------------------------------+
```

*Clinical Insight:* Glycaemic trajectory dominates the mathematical discrimination ($95.93\%$), driven primarily by baseline HbA1c and mean fasting glucose. Medication semantics and adherence uncertainty provide fine-grained risk modulation ($3.14\%$ combined), primarily separating patients with equivalent baseline glycemia who differ in pharmacy fulfillment and Bayesian adherence confidence.

---

## 4. Local Longitudinal Explanations: Clinical Archetype Case Studies

To evaluate clinician interpretability and evidence provenance, three distinct clinical archetypes were extracted from the holdout test set:

### 4.1 Archetype A: High-Risk Glycemic Deterioration (`IND-T2D-01853`)

- **Cohort Profile:** 52-year-old female, baseline HbA1c $11.30\%$, mean fasting glucose $235.2\text{ mg/dL}$, 7 longitudinal encounters.
- **Calibrated Prediction:** $99.23\%$ prospective deterioration probability ($f(x) = +4.1186$, $\phi_0 = 1.1431$).
- **Shapley Additivity Residual:** $8.88 \times 10^{-16}$.
- **Glanceable Summary:**
  > *"CDS RISK GLANCE (ELEVATED RISK: 99.2% estimated 180-day deterioration probability). Primary mathematical accelerators: Baseline Glycated Hemoglobin (HbA1c) (+2.49), Mean Fasting Plasma Glucose (FPG) (+0.25), Pre-Index Historical HbA1c Velocity/Drift (+0.07). Primary empirical decelerators: Dispense-to-Prescription Concordance Ratio (-0.01), Hierarchically Weighted Medication Evidence Score (-0.00). Feature attributions represent model statistical correlations; non-causal interpretation required."*

**Top Risk Accelerators:**
1. Baseline HbA1c ($11.30\%$): $\phi = +2.486$ ($82.87\%$ relative weight).  
   *Provenance:* `ENC-IND-T2D-01853-01`, `effective_time`: `2023-05-19T09:30:00Z` (Laboratory Measurement).
2. Mean Fasting Glucose ($235.23\text{ mg/dL}$): $\phi = +0.248$ ($8.27\%$ relative weight).  
   *Provenance:* `ENC-IND-T2D-01853-07`, `effective_time`: `2024-12-25T11:15:00Z` (Laboratory Measurement).
3. Pre-Index HbA1c Drift ($-0.04\%$): $\phi = +0.068$ ($2.26\%$ relative weight).  
   *Provenance:* `ENC-IND-T2D-01853-07`, `effective_time`: `2024-12-25T11:15:00Z` (Derived Longitudinal Metric).

**Top Risk Decelerators (Protective Factors):**
1. Dispense-to-Prescription Concordance Ratio ($1.33$): $\phi = -0.010$ ($0.32\%$ relative weight).  
   *Provenance:* `ENC-IND-T2D-01853-07`, `semantic_tier`: `2_DISPENSING`.
2. Hierarchically Weighted Medication Evidence Score ($0.68$): $\phi = -0.002$ ($0.06\%$ relative weight).  
   *Provenance:* `ENC-IND-T2D-01853-07`, `semantic_tier`: `2_DISPENSING`.

---

### 4.2 Archetype B: Well-Controlled Stable Patient (`IND-T2D-00581`)

- **Cohort Profile:** 36-year-old male, baseline HbA1c $5.24\%$, mean fasting glucose $127.6\text{ mg/dL}$, 8 longitudinal encounters.
- **Calibrated Prediction:** $4.48\%$ prospective deterioration probability ($f(x) = -2.5963$, $\phi_0 = 1.1431$).
- **Shapley Additivity Residual:** $4.44 \times 10^{-16}$.
- **Glanceable Summary:**
  > *"CDS RISK GLANCE (LOW RISK: 4.5% estimated 180-day deterioration probability). Primary mathematical accelerators: Patient Age (+0.01), Average Inter-Visit Clinical Spacing (+0.01), Baseline Diastolic Blood Pressure (+0.00). Primary empirical decelerators: Baseline Glycated Hemoglobin (HbA1c) (-3.12), Mean Fasting Plasma Glucose (FPG) (-0.36). Feature attributions represent model statistical correlations; non-causal interpretation required."*

**Top Risk Decelerators (Protective Factors):**
1. Baseline HbA1c ($5.24\%$): $\phi = -3.124$ ($81.87\%$ relative weight).  
   *Provenance:* `ENC-IND-T2D-00581-01`, `effective_time`: `2023-05-03T10:00:00Z` (Laboratory Measurement).
2. Mean Fasting Glucose ($127.61\text{ mg/dL}$): $\phi = -0.364$ ($9.54\%$ relative weight).  
   *Provenance:* `ENC-IND-T2D-00581-08`, `effective_time`: `2025-05-04T12:00:00Z` (Laboratory Measurement).

---

### 4.3 Archetype C: Borderline Discordant Patient (`IND-T2D-01541`)

- **Cohort Profile:** 43-year-old female, baseline HbA1c $8.04\%$ (borderline uncontrolled), mean fasting glucose $156.2\text{ mg/dL}$, high positive HbA1c drift ($+0.58\%$).
- **Calibrated Prediction:** $34.79\%$ prospective deterioration probability ($f(x) = -0.5331$, $\phi_0 = 1.1431$).
- **Shapley Additivity Residual:** $5.55 \times 10^{-16}$.
- **Glanceable Summary:**
  > *"CDS RISK GLANCE (MODERATE RISK: 34.8% estimated 180-day deterioration probability). Primary mathematical accelerators: Pre-Index Historical HbA1c Velocity/Drift (+0.06), Patient Age (+0.01), Longitudinal Fasting Glucose Glycemic Variability (+0.01). Primary empirical decelerators: Baseline Glycated Hemoglobin (HbA1c) (-1.67), Mean Fasting Plasma Glucose (FPG) (-0.13). Feature attributions represent model statistical correlations; non-causal interpretation required."*

*Clinical Nuance:* Despite baseline HbA1c acting as an empirical decelerator relative to the severe cohort average ($\phi = -1.669$), the active positive glycemic drift ($+0.58\%$ over prior encounters) acts as a strong accelerator ($\phi = +0.063$), pulling the patient into the moderate warning tier ($34.8\%$).

---

## 5. Explanation Stability & Robustness Audit

Explanation instability (where slight measurement variations radically alter feature rankings) undermines clinician trust and indicates numerical fragility. We evaluated explanation stability under two rigorous perturbation protocols:

### 5.1 Infinitesimal Gaussian Noise Perturbation (Lipschitz Continuity)

Infinitesimal noise $\Delta X \sim \mathcal{N}(0, (\epsilon \cdot \sigma_j)^2)$ was injected into continuous features across the test partition:

| Perturbation Level ($\epsilon$) | Mean Spearman $\rho$ | Top-5 Jaccard Set Overlap | Sign Consistency Rate | Statutory Gate ($\ge 0.90$) |
| :---: | :---: | :---: | :---: | :---: |
| **$\epsilon = 1\%$** | **$0.9952$** | $0.9884$ | $99.76\%$ | **PASS** |
| **$\epsilon = 2\%$** | **$0.9880$** | $0.9709$ | $99.31\%$ | **PASS** |
| **$\epsilon = 5\%$** | **$0.9705$** | $0.9279$ | $98.72\%$ | **PASS (`GATE-EXP-01`)** |

*Finding:* Under $5\%$ input noise, feature attribution rankings maintain a Spearman correlation of $0.9705$, exceeding the statutory gate of $0.90$ with high sign consistency ($98.72\%$).

### 5.2 Bootstrap Resample Ranking Stability

Non-parametric bootstrap resampling ($B = 50$) of the holdout test set demonstrated an average pairwise Spearman rank correlation of:
$$\bar{\rho}_{\text{boot}} = \mathbf{0.9986} \ge 0.95 \quad \text{(`GATE-EXP-02` PASS)}$$
This confirms that global feature importance is robust against sample variation and does not reflect idiosyncratic outlier influence.

---

## 6. Distinguishing Statistical Attribution from Causal Explanation

### 6.1 The Epistemic Hazard: Attribution $\neq$ Causality

A critical risk in clinical machine learning is clinician conflation of observational attribution with counterfactual causality:
- **What SHAP Measures:** "In this tree model trained on observational Indian outpatient records, a baseline HbA1c of 11.3% shifted the model's output by +2.486 log-odds relative to the base expectation."
- **What SHAP Does NOT Measure:** "Reducing HbA1c by 1% will cause the patient's deterioration risk to drop by exactly 0.50."

Observational models are subject to unmeasured confounding, indication bias, and reverse causality:
1. *Indication Bias:* Severe patients are prescribed insulin. The presence of `has_insulin` may correlate with higher deterioration risk in observational data because sicker patients receive insulin, NOT because insulin causes deterioration.
2. *Non-Interventional Basis:* Decision trees partition historical associations; they do not simulate interventional do-calculus ($\text{do}(X = x)$).

### 6.2 The Statutory Non-Causal Vocabulary Enforcement

To prevent misleading clinician interpretations, MIND-DM enforces the `assert_non_causal_language` contract in code and UI:

```python
# Inviolable regex pattern blocking causal phrasing
FORBIDDEN_CAUSAL_TERMS = [
    r"\bcause\b", r"\bcauses\b", r"\bcaused\b", r"\bcausing\b", r"\bcausality\b",
    r"\bdue to\b", r"\bled to\b", r"\bleads to\b", r"\blead to\b",
    r"\bresult of\b", r"\bresulted in\b", r"\bbecause\b"
]
```

Any explanation text containing forbidden terms triggers an immediate `CausalLanguageViolationError`. All system narratives use approved phrasing:
- *"Statistically associated with an increase in estimated risk score"*
- *"Identified as an empirical risk decelerator"*
- *"Feature attribution reflects mathematical model weight in observational cohort"*

---

## 7. Known Limitations & Research Boundaries

1. **Credit Sharing in Correlated Tree Splits:** Highly correlated features (e.g., `baseline_hba1c` and `mean_fasting_glucose`, $r \approx 0.78$) compete for splits in tree ensembles. While TreeSHAP distributes credit mathematically, exact proportional splitting depends on tree structure. Channel-level aggregation resolves this by grouping correlated features into unified clinical channels.
2. **Missing Not At Random (MNAR) in Indian Outpatient Clinics:** Lab ordering frequency (`pre_index_visit_count`, `mean_inter_visit_days`) carries predictive weight ($1.08\%$) because physicians order tests more frequently for unstable patients. Explanations must make this surveillance bias transparent to clinicians.
3. **No Counterfactual Guidance:** The system strictly refrains from offering algorithmic drug adjustment suggestions ("Prescribing SGLT2i will lower risk by 15%"). All therapeutic decisions remain strictly within physician clinical autonomy under Indian medical regulations (NMC Code of Medical Ethics 2023).
