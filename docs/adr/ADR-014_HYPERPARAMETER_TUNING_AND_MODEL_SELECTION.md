# ADR-014: Validation-Only Hyperparameter Tuning, Parsimony Model Selection, and Channel Ablation Policy

**Status:** APPROVED  
**Date:** November 2026  
**Deciders:** Lead ML Researcher, Lead Systems Architect, Clinical Safety Lead, Regulatory Compliance Lead  
**Cross-References:** `INV-01`, `INV-02`, `REQ-ML-007`, `REQ-ML-008`, `ADR-012`, `ADR-013`, `Decision D-025`  

---

## 1. Context and Problem Statement

In developing clinical decision support (CDS) algorithms for longitudinal diabetes management, machine learning models frequently suffer from two severe engineering anti-patterns:
1. **Unconstrained Hyperparameter Overfitting:** Searching over high-capacity parameter spaces using repeated evaluation against held-out partitions, inflating published performance metrics while degrading out-of-distribution clinical generalization.
2. **Architectural Complexity Inflation (Violating Occam's Razor):** Adopting deeper, hyper-parameterized models that achieve marginal, statistically insignificant gains on validation metrics at the expense of severe computational latency, memory footprint, operational fragility, and elevated risk of over-calibrating to non-causal idiosyncrasies.

Under the MIND-DM Master Blueprint (`V2-P30`), the hyperparameter tuning and model selection strategy must be mathematically governed, reproducible, and compliant with statutory clinical safety principles:
- **Acceptance Gate:** Zero peeking at the locked test set during candidate selection.
- **Parsimony Principle:** If a simpler candidate with substantially fewer parameters achieves validation AUROC within $\pm 0.0030$ of the maximum candidate, the simpler model must be chosen.
- **Multi-Seed Stability:** Variance across 5 independent seeds must satisfy $\text{AUROC standard deviation} \le 0.0150$.
- **Clinical Cost Profiling:** The chosen model must be lightweight, verifiable, and economically deployable in AWS Mumbai (`ap-south-1`).

---

## 2. Decision Drivers

1. **Test Set Inviolability:** The test set must be locked cryptographically and accessed strictly once after the candidate configuration and calibration parameters are frozen.
2. **Occam's Razor / Parsimony Criterion:** Penalize unnecessary complexity. Favor shallow decision depths (fewer interaction terms) and compact tree ensembles to facilitate post-hoc clinical explainability (SHAP) and low-latency inference.
3. **Multi-Seed Algorithmic Stability:** Enforce reproducible initialization across clinical retraining pipelines, ensuring model behavior is not an artifact of random seed luck.
4. **Channel Ablation Verification:** Explicitly quantify the marginal utility of each data channel (glycaemic trajectory, 5-tier medication semantics, and Bayesian adherence uncertainty).
5. **Calibrated Clinical Reliability:** Bound the Brier score to $\le 0.12$ on both validation and locked test partitions.

---

## 3. Considered Options

- **Option A (Greedy Maximum-Validation Metric Selection):** Select the hyperparameter configuration that yields the absolute highest validation AUROC regardless of tree depth, leaf count, or generalization gap.
- **Option B (Randomized Cross-Validation with Test Peek):** Continually tune parameters across both validation and test folds using Bayesian optimization. *(Violates Acceptance Gate)*.
- **Option C (Predeclared Validation Grid with Occam's Parsimony Policy & Single Test Freeze):** Predeclare a discrete grid of 16 CatBoost candidates across depth `[3, 4]`, iterations `[75, 100]`, learning rate `[0.03, 0.05]`, and l2 regularizer `[3.0, 5.0]`. Apply an automated parsimony filter ($\tau = 0.0030$). Evaluate multi-seed stability across 5 seeds. Once frozen, evaluate strictly once against the locked test partition.

---

## 4. Decision Outcome

**Chosen Option:** **Option C (Predeclared Validation Grid with Occam's Parsimony Policy & Single Test Freeze)**.

### Architectural Decisions Codified (Decision D-025)

1. **Predeclared Grid Space (16 Candidates):**
   - Candidate parameter space bounded to tree depths 3 and 4, ensemble iterations 75 and 100, learning rate 0.03 and 0.05, and $L_2$ leaf regularization 3.0 and 5.0.
   - All tuning executed strictly on the validation partition (`data/processed/validation.parquet`), with zero exposure to `test.parquet`.

2. **Empirical Parsimony Selection:**
   - Maximum candidate: `TRIAL_06` (Depth 4, 100 iterations, lr 0.05, l2 3.0) achieved Validation AUROC **0.9679** with **1,600 effective leaves**.
   - Parsimonious candidate: `TRIAL_01` (Depth 3, 75 iterations, lr 0.03, l2 3.0) achieved Validation AUROC **0.9673** with **600 effective leaves**.
   - The AUROC delta is $\Delta = 0.0006 \le 0.0030$, while `TRIAL_01` has **62.5% fewer parameters**, a smaller generalization gap (0.0048 vs 0.0094), and superior stability.
   - Per the Parsimony Policy, **`TRIAL_01` is selected as the frozen model**.

3. **Multi-Seed Stability Verification:**
   - Evaluated across seeds `[42, 101, 2024, 777, 999]`.
   - Mean Validation AUROC: **0.9661 $\pm$ 0.0009** ($95\%\text{ CI } [0.9644, 0.9678]$).
   - Standard deviation ($0.0009$) is an order of magnitude below the maximum permissible threshold of $0.0150$.

4. **Channel Ablation Attribution Hierarchy:**
   - Baseline Full Model Validation AUROC: **0.9673**
   - Ablation 1 (Remove `glycaemic_trajectory`): AUROC drops by **-0.4214** to **0.5460** (dominant longitudinal backbone).
   - Ablation 2 (Remove `5tier_semantics_and_discordance`): AUROC drops by **-0.0005**, ECE increases by **+0.0019** (critical for probability calibration).
   - Ablation 3 (Remove `adherence_bayesian_uncertainty`): AUROC drops by **-0.0019** to **0.9654** (quantifies epistemic non-compliance risk).
   - Clinical Demographics Only: AUROC **0.5432** (demonstrates absolute inadequacy of non-temporal snapshot assessment).

5. **Resource and Computational Cost Profile:**
   - Parameter size on disk: **41.50 KB** (600 leaves total).
   - Single-sample inference latency: **0.0022 milliseconds** ($454,545\text{ inferences/sec}$).
   - Sovereign Cloud Inference Cost (AWS Mumbai `ap-south-1`, `t4g.small`): **₹0.000030 per 10,000 patient inferences**.

6. **Locked-Test Set Final Evaluation (Executed Once):**
   - Test AUROC: **0.9567** (Validation: 0.9673, generalization delta: 0.0106).
   - Test AUPRC: **0.9755**.
   - Test Brier Score: **0.0770** ($\le 0.12$ PASS).
   - Test Expected Calibration Error (ECE): **0.0382**.

---

## 5. Consequences and Trade-offs

### Positive Consequences
- **Elimination of P-Hacking:** Predeclared grid search with automated parsimony gates prevents post-hoc cherry-picking.
- **Maximum Interpretability:** Depth-3 decision trees limit feature interaction terms to at most 3-way interactions, facilitating robust tree SHAP explanations and clinician trust.
- **Extreme Cost Efficiency:** 41 KB footprint and sub-microsecond latency allow effortless edge or micro-container execution without GPU hardware requirements.
- **Guaranteed Calibration:** Brier score 0.0770 easily satisfies clinical reliability standards.

### Negative Consequences and Mitigations
- *Constraint:* Depth-3 trees may not model complex 4th-order or higher clinical interactions.
- *Mitigation:* The empirical grid demonstrated that deeper trees (Depth 4) added only 0.0006 AUROC while doubling generalization gap variance; higher-order interactions showed no statistically significant clinical advantage.

---

## 6. Verification and Audit Trail

- Implementation: `src/mind_dm/optimization/tuning_study.py`
- Test Suite: `tests/optimization/test_v2_p30_tuning_and_ablation.py` (7 unit tests, 100% passing)
- Execution Script: `scripts/run_v2_p30_tuning_and_ablation.py`
- Result Manifest: `data/manifests/V2-P30_TUNING_AND_ABLATION_RESULTS.json`
- Research Documentation: `docs/research/V2-P30_HYPERPARAMETER_TUNING_AND_ABLATION_STUDY.md`
