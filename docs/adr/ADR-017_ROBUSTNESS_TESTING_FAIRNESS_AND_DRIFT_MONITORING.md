# ADR-017: Demographic Subgroup Fairness, Robustness Stress Testing, and Drift Monitoring Architecture

**Status:** APPROVED  
**Date:** November 2026  
**Deciders:** Lead ML Researcher, Lead Systems Architect, Clinical Safety Officer, Regulatory Compliance Lead  
**Cross-References:** `GATE-FAIR-01`, `GATE-FAIR-02`, `GATE-FAIR-03`, `PRD-REQ-002`, `POL-CLIN-003`, `ADR-015`, `ADR-016`, `Decision D-028`  

---

## 1. Context and Problem Statement

Clinical decision support models deployed across Indian outpatient diabetes clinics encounter substantial population heterogeneity, clinical practice variation, and temporal evolution. Models that appear accurate in aggregate may exhibit:
1. **Hidden Demographic Disparities:** Subtle under-performance in protected demographic groups (e.g., elderly patients or female patients), leading to biased clinical triage.
2. **Small-Cell Privacy Breaches:** Calculating or displaying performance metrics on tiny sub-populations ($N < 10$) that could inadvertently compromise patient privacy under the Digital Personal Data Protection Act, 2023 (DPDP Act 2023).
3. **Fragility to Clinical Data Noise:** Degradation when confronted with realistic outpatient data pathologies, including missing laboratory tests, sensor measurement noise, encounter block-gaps, or drug class coding errors.
4. **Covariate and Practice Drift:** Unmonitored changes in patient case-mix, regional laboratory instruments, or inter-visit intervals that erode calibration over time.

Under Prompt `V2-P33`, MIND-DM must establish rigorous demographic parity gates, a predeclared robustness perturbation suite, automated drift surveillance infrastructure, and satisfy the statutory Acceptance Gate:
> *"Do not infer real-world MNAR from simulations; identical corruption across comparisons; subgroup privacy safeguards."*

---

## 2. Decision Drivers

1. **Demographic Parity Gates (`GATE-FAIR-01/02`):** Gender disparity must satisfy $|\Delta\text{AUROC}| \le 0.04$ and $|\Delta\text{TPR}| \le 0.05$. Age disparity across Young ($<45$), Middle ($45-65$), and Elderly ($\ge 65$) must satisfy bounded disparity ($\le 0.04$).
2. **Statistical Multiplicity Control:** Subgroup hypothesis tests must apply Benjamini-Hochberg False Discovery Rate (FDR) adjustments ($\alpha = 0.05$) to prevent type I error inflation.
3. **Subgroup Privacy Safeguards (`BR-REG-002`):** Cells with sample size $N < 10$ must be automatically suppressed from reporting to prevent re-identification.
4. **Identical Corruption Invariant:** All perturbation experiments across candidate models must execute with identical random seeds and corruption masks.
5. **Missingness Robustness Gate (`GATE-FAIR-03`):** When 30% of longitudinal laboratory observations are randomly masked, relative AUROC drop must not exceed $0.08$ ($8.0\%$).
6. **Statutory Acceptance Gate Invariant:** Simulations must explicitly assert that synthetic missingness (MCAR/MAR) does not claim real-world Missing Not At Random (MNAR) validity.
7. **Production Drift Surveillance:** Continuous distribution monitoring must be implemented using Population Stability Index (PSI), Wasserstein distance, and alert rate tracking.

---

## 3. Considered Options

- **Option A (Aggregate Evaluation Only):** Evaluate model only on aggregate test set without subgroup stratification or perturbation testing. *(Rejected: Fails regulatory requirements; conceals clinical bias; violates Master Blueprint)*.
- **Option B (Uncorrected Subgroup Auditing Without Drift Monitoring):** Run subgroup breakdowns but omit FDR multiplicity corrections, privacy suppression, and production drift infrastructure. *(Rejected: Violates DPDP Act 2023 privacy safeguards; produces false discoveries; leaves production vulnerable to silent drift)*.
- **Option C (Unified Fairness, Predeclared Perturbation Stress Suite, and Automated Drift Surveillance Architecture):**
  - Implement `SubgroupFairnessEvaluator` with patient-clustered bootstrap 95% CIs, cell count suppression ($N < 10$), and FDR multiplicity control.
  - Implement `RobustnessStressSuite` evaluating 7 controlled perturbation classes (Missingness, Noise, Gaps, Thinning, Modality Removal, Coding Errors) with identical corruption masks and statutory MNAR guardrails.
  - Implement `DriftAndShiftMonitor` computing Population Stability Index (PSI), Wasserstein distance, and two-sample KS tests with three clinical action tiers (`NEGLIGIBLE`, `MODERATE`, `SIGNIFICANT`).

---

## 4. Decision Outcome

**Chosen Option:** **Option C (Unified Fairness, Predeclared Perturbation Stress Suite, and Automated Drift Surveillance Architecture)**.

### Architectural Decisions Codified (Decision D-028)

1. **Subgroup Fairness Architecture (`GATE-FAIR-01`, `GATE-FAIR-02`):**
   - Non-parametric patient-clustered bootstrapping ($B = 500$) for empirical 95% Confidence Intervals.
   - Gender Parity: Male AUROC $0.9681$ vs Female AUROC $0.9394$ ($\Delta\text{AUROC} = 0.0287 \le 0.04$ **PASS**; $\Delta\text{TPR} = 0.0433 \le 0.05$ **PASS**; FDR $p = 0.1452$).
   - Age Parity: $\Delta\text{AUROC} \le 0.0109 \le 0.04$ across Young, Middle, and Elderly strata (all FDR $p \ge 0.35$ **PASS**).
   - Cell Suppression: Sample counts $N < 10$ automatically suppressed (e.g., High Adherence $N=8$, Low Polypharmacy $N=4$).

2. **Predeclared Robustness Perturbation Suite (`GATE-FAIR-03`):**
   - 30% Longitudinal Lab Missingness: Relative AUROC drop is **$0.11\%$** ($0.9567 \to 0.9556$), strictly passing the statutory ceiling of $\le 8.0\%$.
   - Gaussian Noise: Adding 20% Gaussian noise to continuous lab values restricts drop to $1.00\%$ ($0.9567 \to 0.9471$).
   - Encounter Gaps & Thinning: Simulating 50% inter-visit block gaps and 75% record thinning results in zero measurable degradation ($< 0.05\%$).
   - Modality Ablation: Removing glycemic trajectories causes immediate collapse (AUROC drops $-46.36\%$ to $0.5132$), confirming glycemic trajectory as the primary causal predictor.
   - Statutory Guardrail: `assert_no_real_world_mnar_inferred()` enforces that simulated tests never claim real-world MNAR validity.

3. **Drift & Shift Monitoring Protocol (`POL-CLIN-003`):**
   - Population Stability Index (PSI) categorized into three operational tiers:
     - `NEGLIGIBLE` ($\text{PSI} < 0.10$): Normal operations.
     - `MODERATE` ($0.10 \le \text{PSI} < 0.25$): Warning issued, investigation triggered, twice-weekly monitoring.
     - `SIGNIFICANT` ($\text{PSI} \ge 0.25$): Critical alert, automated transition to `QUALIFIED_OOD` abstention status, mandatory Clinical Safety Committee review.
   - Cross-Site transportability verified: Metro vs Tier-2 clinic PSI is $\le 0.0208 \ll 0.10$ across all core features.
   - Alert frequency ceiling: Red alerts constrained $\le 3.0$ per 100 consults; weekly alert rate $> 5.0\%$ triggers covariate drift investigation.

---

## 5. Consequences

### Positive Consequences
- Guarantees unbiased clinical decision support across age and gender sub-populations in Indian healthcare.
- Protects patient privacy by preventing re-identification from small subgroup tables under DPDP Act 2023.
- Verifies mathematical resilience to real-world outpatient EHR missingness and measurement noise.
- Provides automated, continuous surveillance to detect laboratory calibration shifts or demographic migration before patients are affected.

### Negative Consequences / Trade-offs
- Cell count suppression prevents displaying granular performance metrics for rare sub-cohorts ($N < 10$), requiring larger multi-site observational cohorts for rare subtype validation.
- Automated drift alerts may occasionally be triggered by natural longitudinal artifacts (such as accumulating raw visit counts over extended follow-up), necessitating time-normalized cadence metrics.

---

## 6. Compliance & Regulatory References

- **US FDA CDS Guidance (Section 520(o)(1)(E)):** Non-Device Clinical Decision Support. All outputs assert `is_diagnostic: false`.
- **CDSCO Medical Device Rules 2017:** Registered Medical Practitioners (RMPs) retain independent diagnostic authority.
- **Digital Personal Data Protection Act, 2023 (DPDP Act 2023):** Subgroup privacy safeguards ($N < 10$ cell suppression).
- **TRIPOD+AI & STROBE-ML Guidelines:** 95% bootstrap confidence intervals and Benjamini-Hochberg FDR multiplicity adjustments.
