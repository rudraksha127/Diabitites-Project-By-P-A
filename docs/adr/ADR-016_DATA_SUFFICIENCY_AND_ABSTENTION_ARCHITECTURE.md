# ADR-016: Minimum Longitudinal Data Sufficiency, Split Conformal Prediction, and Clinical Abstention Architecture

**Status:** APPROVED  
**Date:** November 2026  
**Deciders:** Lead ML Researcher, Lead Systems Architect, Clinical Safety Lead, Regulatory Compliance Officer  
**Cross-References:** `INV-04`, `BR-CDS-002`, `BR-CDS-003`, `GATE-STA-03`, `ADR-014`, `ADR-015`, `Decision D-027`  

---

## 1. Context and Problem Statement

A fatal vulnerability in clinical decision support systems is **false precision**—providing numerical probability estimates and alerts on patients whose clinical records are insufficient, stale, or physiologically anomalous. 

In outpatient Type 2 Diabetes care:
1. Patients frequently present with only a single recent lab slip, where longitudinal trajectory cannot be established.
2. Patients return after long follow-up gaps (> 18 months), where intervening lifestyle and pharmacotherapy changes make old lab results obsolete.
3. Uncalibrated lab equipment or severe acute illness can produce extreme laboratory outliers outside trained feature bounds.
4. Conventional machine learning classifiers always output point probabilities (e.g. $p = 0.52$), concealing whether the model is statistically confident or epistemically ambiguous.

Under Prompt `V2-P32`, MIND-DM must establish rigorous data sufficiency gates, conformal coverage guarantees ($\ge 90\%$), and automated abstention protocols to satisfy the statutory Acceptance Gate:
> *"No false precision; system suppresses/qualifies output when evidence is insufficient or stale."*

---

## 2. Decision Drivers

1. **Test Set Coverage Guarantee (`GATE-STA-03`):** Split conformal prediction sets must achieve guaranteed empirical marginal coverage $\ge 90.0\%$ at significance level $\alpha = 0.10$.
2. **Deterministic Data Sufficiency Interception (`BR-CDS-003`):** The system must intercept and abstain when visits $< 2$, record recency $> 540$ days (18 months), or observation span $< 60$ days.
3. **Transparent Epistemic Ambiguity:** Borderline cases where the model cannot distinguish classes at 90% confidence must be qualified as doubletons $\{0, 1\}$, rather than forced into arbitrary binary classifications.
4. **Physiological Boundary Auditing:** Physiological extremes (e.g., HbA1c $> 16.5\%$ or fasting glucose $> 450\text{ mg/dL}$) must trigger qualified OOD review.
5. **Statutory Non-Device CDS Boundary (`INV-04`):** All responses assert `is_diagnostic: false` and carry statutory disclaimers.

---

## 3. Considered Options

- **Option A (Point Prediction with Static Disclaimer):** Output standard probabilities and let clinicians judge data adequacy from the chart. *(Violates Acceptance Gate; introduces severe false precision risk)*.
- **Option B (Ad-Hoc Rule-Based Abstention Only):** Suppress outputs for sparse visits, but provide uncalibrated point estimates without conformal prediction intervals. *(Violates BR-CDS-002 and GATE-STA-03)*.
- **Option C (Unified Sufficiency + Split Conformal + OOD Abstention Engine):** Enforce four-tier data sufficiency checks, compute finite-sample split conformal prediction sets at $\alpha = 0.10$, audit physiological boundaries, and route outputs across five operational delivery statuses (`EVALUATED`, `QUALIFIED_UNCERTAIN`, `QUALIFIED_OOD`, `ABSTAINED_SPARSE_DATA`, `ABSTAINED_STALE_DATA`).

---

## 4. Decision Outcome

**Chosen Option:** **Option C (Unified Sufficiency + Split Conformal + OOD Abstention Engine)**.

### Architectural Decisions Codified (Decision D-027)

1. **Split Conformal Prediction Framework (`GATE-STA-03`):**
   - Non-conformity score $s_i = 1 - \hat{p}(y_i \mid x_i)$ calibrated on validation partition ($N = 750$).
   - Conformal non-conformity quantile: $\hat{q} = 0.4070$ at $\alpha = 0.10$.
   - Prediction set: $C(x) = \{ y : \hat{p}(y \mid x) \ge 1 - \hat{q} \}$.
   - Non-empty set regularization: Borderline zone ($0.4070 < \hat{p} < 0.5930$) designated as doubleton $\{0, 1\}$ representing epistemic ambiguity.
   - Locked-test empirical coverage: **91.60%** (exceeds statutory $\ge 90.0\%$ gate).
   - Informational efficiency: **97.60% singletons** ($\{1\}$ or $\{0\}$), **2.40% doubletons** ($\{0, 1\}$), **0.00% empty sets**.

2. **Longitudinal Data Sufficiency Bounds (`BR-CDS-003`):**
   - Minimum visits: $\ge 2$ distinct encounters.
   - Maximum recency: $\le 540\text{ days}$ (18 months); older records flagged as stale.
   - Minimum history span: $\ge 60\text{ days}$.
   - Missing critical labs: Baseline HbA1c mandatory.
   - Violation action: Deterministic output suppression (`status: ABSTAINED`), display neutral timeline, recommend fresh lab order.

3. **Physiological Boundary Auditing (OOD Protection):**
   - Enforces physiological limits: age $[18, 95]$, HbA1c $[4.0, 16.5\%]$, fasting glucose $[40, 450\text{ mg/dL}]$, SBP $[70, 240\text{ mmHg}]$, DBP $[40, 140\text{ mmHg}]$.
   - Violation action: Delivery status converted to `QUALIFIED_OOD`, alert treating physician to audit laboratory specimen integrity.

4. **Clinical UI/API Delivery Contract:**
   - Formalized via Pydantic v2 `QualifiedWarningCard`.
   - Injects data freshness (days elapsed), conformal prediction set, plain-language clinical explanation, and statutory disclaimer (`is_diagnostic: false`).

---

## 5. Consequences and Trade-offs

### Positive Consequences
- **Total Elimination of False Precision:** Doctors are never shown spurious probabilities for patients with 1 visit or 2-year-old labs.
- **Mathematically Guaranteed Uncertainty:** Conformal prediction intervals guarantee $\ge 90\%$ coverage without distribution assumptions.
- **Preserved Clinical Authority:** Doctors receive explicit data freshness indicators and actionable recommendations to order fresh labs.

### Negative Consequences and Mitigations
- *Constraint:* ~2.4% of patients in the borderline risk zone receive doubletons $\{0, 1\}$.
- *Mitigation:* This transparently communicates model limitations, prompting clinicians to conduct in-depth clinical review rather than relying blindly on an ambiguous algorithm score.

---

## 6. Verification and Audit Trail

- Implementation: `src/mind_dm/evaluation/abstention.py`
- Test Suite: `tests/uncertainty/test_v2_p32_uncertainty_and_abstention.py` (17 tests, 100% passing)
- Execution Script: `scripts/run_v2_p32_uncertainty_and_abstention.py`
- Result Manifest: `data/manifests/V2-P32_ABSTENTION_RESULTS.json`
- Research Documentation: `docs/research/V2-P32_UNCERTAINTY_AND_ABSTENTION_REPORT.md`
- Clinical Policy: `docs/clinical/V2-P32_MINIMUM_DATA_SUFFICIENCY_POLICY.md` (`POL-CLIN-002`)
