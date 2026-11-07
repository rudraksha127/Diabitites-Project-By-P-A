# ADR-013: Medication-Aware Temporal Fusion and Semantic Adherence Representation Strategy

**Status:** APPROVED  
**Date:** November 2026  
**Deciders:** Lead ML Researcher, Clinical Pharmacologist, Systems Architect, Regulatory Lead  
**Cross-References:** `INV-02`, `PRD-REQ-002`, `REQ-F-010`, `REQ-F-012`, `REQ-SAFE-001`, `ADR-005`, `ADR-010`, `ADR-012`, `Decision D-024`  

---

## 1. Context and Problem Statement

In ambulatory diabetes management, electronic health record (EHR) models frequently commit a severe clinical fallacy: **treating an issued prescription order as identical to actual medication ingestion**. 

In Indian outpatient care:
1. Patients face high out-of-pocket medication expenditures, leading to voluntary pill-splitting, delayed refills, and primary non-adherence (failing to fill an initial prescription).
2. Gastrointestinal side-effects (e.g., metformin-induced distress) lead to unrecorded patient-initiated dose reductions.
3. Over-the-counter purchases and fragmented pharmacy fills across multiple retail stores mean electronic prescription records do not represent true medication possession.

Standard machine learning baselines represent medication exposure via naive binary flags (`on_metformin = 1`, `on_insulin = 1`). This introduces massive confounding by indication (sicker patients receive more drugs) and fails to capture compliance. How should MIND-DM represent medication history, semantic evidence tiers, temporal intervals, and adherence uncertainty without violating regulatory boundaries or clinical safety?

---

## 2. Decision Drivers

1. **Inviolable 5-Tier Semantic Hierarchy (`INV-02`):** Orders, dispensing events, bedside administration, patient self-reports, and sensor-verified ingestions must remain strictly distinct and never conflated.
2. **Epistemic Adherence Uncertainty Quantification (RQ8):** Proportion of Days Covered (PDC) must be represented probabilistically (Beta-Binomial posterior) to reflect observation span data sufficiency.
3. **Primary Non-Adherence & Semantic Discordance (RQ9):** The system must compute explicit discordance metrics between prescription orders and pharmacy fulfillments.
4. **Validation-Only Platt Calibration:** Predicted risk probabilities must satisfy the statutory **Brier score $\le 0.12$** gate.
5. **Statutory Non-Device CDS Boundary:** The model must predict *observational risk under observed practice patterns*, strictly avoiding causal drug efficacy or treatment claims (`is_diagnostic: false`).

---

## 3. Considered Options

- **Option A (Naive Binary Flags):** Represent active medications as binary indicators ($0/1$) at index time, ignoring tiers and adherence.
- **Option B (Deterministic Continuous PDC Only):** Add point-estimate Proportion of Days Covered without uncertainty quantification or tier segregation.
- **Option C (Multi-Channel Medication-Aware Temporal Fusion with Beta-Binomial Uncertainty):** Model 5-tier semantic counts with calibrated evidence weights, compute primary non-adherence and tier discordance ratios, quantify Bayesian adherence uncertainty via Beta-Binomial conjugate posteriors, and fuse with longitudinal glycaemic trajectories.

---

## 4. Decision Outcome

**Chosen Option:** **Option C (Multi-Channel Medication-Aware Temporal Fusion with Beta-Binomial Uncertainty)**.

### Architectural Invariants Codified (Decision D-024)
1. **5-Tier Semantic Differentiation:**
   - Every medication event belongs to exactly one tier: `1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, or `5_VERIFIED_INGESTION`.
   - Observational evidence weights are assigned: $w_5 = 1.00, w_3 = 0.95, w_2 = 0.75, w_4 = 0.60, w_1 = 0.40$.
2. **Bayesian Adherence Quantification (RQ8):**
   - Adherence is modeled as $\theta \sim \text{Beta}(\alpha_0 + k, \beta_0 + N - k)$.
   - Posterior mean, posterior variance, and 95% Bayesian credible interval width are extracted as continuous features.
3. **Semantic Discordance Metrics:**
   - `is_primary_non_adherent`: Flagged when Tier 1 prescription exists but Tier 2 dispensing is 0.
   - `dispense_to_prescription_ratio`: Ratio capturing fill fulfillment.
   - `self_report_to_dispense_ratio`: Ratio capturing self-report discordance.
4. **Causal Index-Time Isolation:**
   - All feature extraction strictly enforces $t \le t_{\text{index}}$; any future event triggers an immediate runtime exception.
5. **Statutory Non-Device CDS Watermark:**
   - All algorithmic payloads carry `is_diagnostic: false` and statutory disclaimers under US FDA 520(o) and CDSCO Medical Device Rules 2017.

---

## 5. Consequences & Trade-Offs

### Positive Consequences
- Prevents clinical confounding where unfulfilled prescriptions are assumed to confer therapeutic benefit.
- Equips gradient boosted trees with explicit data sufficiency signals via posterior variance.
- Satisfies the Brier score calibration gate (Brier = 0.0757 $\le 0.12$, ECE = 0.0327).
- Bounded stability under $\pm 20\%$ non-adherence noise ($|\Delta\text{AUROC}| \le 0.0008 \ll 0.03$).

### Negative Consequences / Trade-Offs
- Feature dimension increases from 17 in naive models to 36 in the fused model.
- Requires robust pharmacy dispensing and patient recall logging; where unavailable, Bayesian prior variance expands to reflect unmeasured adherence.

---

## 6. Verification & Audit Trail

- Automated Test Suite: `tests/fusion/test_v2_p29_medication_fusion.py` (9/9 passing).
- Benchmarking Runner: `scripts/benchmark_medication_temporal_fusion.py`.
- Benchmark Manifest: `data/manifests/V2-P29_MEDICATION_FUSION_RESULTS.json`.
- Research Benchmark Report: `docs/research/V2-P29_MEDICATION_AWARE_TEMPORAL_FUSION_REPORT.md`.
