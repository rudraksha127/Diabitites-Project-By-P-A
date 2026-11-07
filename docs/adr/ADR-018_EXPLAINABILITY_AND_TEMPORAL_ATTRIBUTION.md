# ADR-018: Explainability, Exact TreeSHAP Attribution, and Temporal Evidence Provenance Architecture

**Status:** APPROVED  
**Date:** November 2026  
**Deciders:** Lead ML Researcher, Lead Systems Architect, Clinical Safety Officer, Regulatory Compliance Lead  
**Cross-References:** `GATE-EXP-01`, `GATE-EXP-02`, `GATE-EXP-03`, `GATE-EXP-04`, `GATE-EXP-05`, `PRD-REQ-002`, `POL-CLIN-004`, `ADR-016`, `ADR-017`, `Decision D-029`  

---

## 1. Context and Problem Statement

Clinical decision support systems deployed in outpatient diabetes management must provide transparent, glanceable explanations to registered clinicians. However, standard machine learning explainability suffers from severe clinical and regulatory pitfalls:
1. **The Causal Conflation Hazard:** Clinicians frequently confuse statistical feature attribution (e.g. positive SHAP value for baseline HbA1c) with interventional clinical causality (assuming that lowering that specific variable will deterministically avert prospective deterioration).
2. **Missing Lineage and Untraceable Scores:** Presenting arbitrary "importance percentages" without linking them to recorded EHR encounters, sample collection dates (`effective_time`), or laboratory PDF documents breeds distrust or introduces undetected data entry errors into patient care.
3. **Instability under Measurement Noise:** Many post-hoc explainers (such as sampling-based LIME or kernel SHAP) produce fluctuating explanations under minor numerical noise, confusing clinicians.
4. **Regulatory Violation:** Failing to assert non-diagnostic status or using prescriptive language risks classification as an unregulated medical device under US FDA 520(o) and CDSCO Medical Device Rules 2017.

Under Prompt `V2-P34`, MIND-DM must establish exact feature attribution, full temporal and semantic evidence provenance, explanation stability validation, and satisfy the statutory Acceptance Gate:
> *"Never state a feature caused deterioration; explanations trace to available records and model version."*

---

## 2. Decision Drivers

1. **Exact Shapley Additivity (`GATE-EXP-03`):** Every local patient attribution must mathematically satisfy $\sum \phi_j + \phi_0 = f(x)$ with residual error $\le 10^{-4}$.
2. **Inviolable Non-Causal Vocabulary (`GATE-EXP-04`):** Explanation services must strictly prohibit causal phrasing ("cause", "due to", "led to", "result of", "because") and mandate observational attribution language ("associated with", "correlated with", "empirical risk accelerator").
3. **Evidence Lineage & Provenance Tracking:** Every attributed feature must trace back to its `effective_time`, `recorded_time`, `encounter_id`, and `model_version`.
4. **Explanation Stability under Perturbation (`GATE-EXP-01`):** Feature attribution rankings must maintain Spearman rank correlation $\rho \ge 0.90$ under $5\%$ Gaussian measurement noise.
5. **Global Importance Bootstrap Stability (`GATE-EXP-02`):** Mean absolute feature ranking must achieve Spearman rank correlation $\rho \ge 0.95$ across bootstrap cohort resamples ($B = 50$).
6. **30-Second Glanceable UI Architecture:** Outpatient clinicians must be able to comprehend risk drivers in $\le 30$ seconds via top-3 accelerators and top-2 decelerators.
7. **Statutory Non-Device CDS Assertion (`GATE-EXP-05`):** All explanation payloads must permanently carry `is_diagnostic: false` and statutory non-diagnostic disclaimers.

---

## 3. Considered Options

- **Option A (Heuristic Feature Importance / Global Tree Weights):** Display global Gini or split-frequency feature importance on the dashboard. *(Rejected: Provides zero patient-level local attribution; fails to explain individual patient risk; violates acceptance gate)*.
- **Option B (Model-Agnostic Sampling LIME / Kernel SHAP):** Apply perturbation-based LIME or Kernel SHAP across inference requests. *(Rejected: High computational latency [>500ms]; sampling variance produces unstable feature rankings across consecutive runs; lacks exact mathematical additivity)*.
- **Option C (Native Exact TreeSHAP with Temporal Provenance Lineage and Non-Causal Contract):**
  - Implement native polynomial-time TreeSHAP on the parsimonious CatBoost ensemble in $\mathcal{O}(TLD^2)$ time ($<10\text{ms}$ latency).
  - Enforce exact additivity ($\sum \phi_j + \phi_0 = f(x)$).
  - Map each feature to 4-tier timestamps, encounter IDs, and 5-tier medication semantics.
  - Implement runtime regex validation blocking all causal terminology.
  - Certify explanation stability under noise ($\rho \ge 0.90$) and bootstrap resampling ($\rho \ge 0.95$).

---

## 4. Decision Outcome

**Chosen Option:** **Option C (Native Exact TreeSHAP with Temporal Provenance Lineage and Non-Causal Contract)**.

### Architectural Decisions Codified (Decision D-029)

1. **Attribution Engine (`TreeShapExplainer`):**
   - Native C++ TreeSHAP execution within CatBoost yields exact logit-scale Shapley values.
   - Evaluated on holdout test partition ($N = 750$): Additivity residual observed at $8.88 \times 10^{-16}$, strictly satisfying `GATE-EXP-03`.
   - Multi-channel decomposition allocates global predictive importance across 5 channels:
     * Glycaemic Trajectory: $95.93\%$
     * Medication Semantics: $2.06\%$
     * Adherence Evidence: $1.08\%$
     * Clinical Demographics: $0.75\%$
     * Medication Regimen Binary: $0.18\%$

2. **Inviolable Non-Causal Language Enforcement (`POL-CLIN-004`):**
   - `assert_non_causal_language` contract executed across all local explanations and glance summaries. Zero violations observed (`GATE-EXP-04` PASS).
   - Prohibits counterfactual therapeutic directives; reinforces physician autonomy under NMC 2023 regulations.

3. **Temporal Provenance & Audit Trail:**
   - Every feature is paired with an `EvidenceProvenance` object containing `effective_time`, `recorded_time`, `encounter_id`, `semantic_tier` (if medication), and `model_version` (`v2.0-parsimonious-catboost-trial01`).

4. **Explanation Stability Certification:**
   - Perturbation Stability: Spearman rank correlation of $\mathbf{0.9705}$ under $5\%$ Gaussian noise, surpassing the statutory gate of $0.90$ (`GATE-EXP-01` PASS).
   - Bootstrap Ranking Stability: Spearman correlation of $\mathbf{0.9986}$ across 50 resamples, surpassing the gate of $0.95$ (`GATE-EXP-02` PASS).
   - Top-5 feature sign consistency maintained at $98.72\%$.

5. **30-Second Glanceable Clinical Presentation:**
   - Structured three-tier visual hierarchy: (1) 30-second glance card with top-3 accelerators and top-2 decelerators; (2) 1-click provenance drilldown; (3) full audit log.

---

## 5. Consequences

### Positive Consequences
- Clinicians receive transparent, mathematically grounded explanations that do not mislead regarding causality.
- Rapid 1-click verification of source laboratory and pharmacy records minimizes risk of action on corrupted data.
- Sub-10ms inference latency enables real-time explanation rendering during EHR encounter load.
- Absolute compliance with US FDA 520(o) and CDSCO Medical Device Rules 2017 non-device CDS exclusions.

### Negative Consequences / Trade-offs
- TreeSHAP evaluates correlations within the observational training distribution; it cannot estimate the effect of unobserved interventions or novel drug combinations.
- Highly correlated features (e.g., fasting glucose and HbA1c) share credit across decision paths, requiring channel-level aggregation for optimal clinical interpretation.
