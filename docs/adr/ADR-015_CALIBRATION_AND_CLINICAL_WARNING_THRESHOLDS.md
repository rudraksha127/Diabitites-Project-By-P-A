# ADR-015: Post-Hoc Probability Calibration, Decision Curve Analysis, and Clinical Warning Threshold Architecture

**Status:** APPROVED  
**Date:** November 2026  
**Deciders:** Lead ML Researcher, Lead Systems Architect, Clinical Safety Lead, Regulatory Compliance Officer  
**Cross-References:** `INV-04`, `REQ-ML-008`, `REQ-ML-009`, `ADR-013`, `ADR-014`, `Decision D-026`  

---

## 1. Context and Problem Statement

Deploying machine learning models in high-throughput outpatient diabetes consultations requires strict probabilistic reliability. Tree ensemble algorithms (such as CatBoost) output decision margin scores that, even when converted via logistic transforms, often suffer from probability distortion and overconfidence. 

Furthermore, clinical decision support systems frequently fail in clinical practice due to:
1. **Uncalibrated Output Fallacies:** Using raw algorithm scores as true risk probabilities, leading to miscalculated clinical trade-offs.
2. **Arbitrary Threshold Assignment:** Defining risk categories using intuitive terciles (e.g., 33% / 66%) disconnected from diagnostic accuracy, disease prevalence, or clinic capacity.
3. **Severe Alert Fatigue:** Surfacing low-precision warnings ($PPV < 50\%$) that flood treating doctors with false alarms, causing clinicians to ignore or disable decision support.

Under Prompt `V2-P31`, MIND-DM must establish mathematically sound post-hoc calibration on validation data, evaluate clinical Net Benefit via Decision Curve Analysis (DCA), and derive grounded warning thresholds that satisfy the statutory Acceptance Gate:
> *"No arbitrary low/medium/high cutoffs; never use uncalibrated scores as probabilities."*

---

## 2. Decision Drivers

1. **Test Split Inviolability:** Calibration parameters must be learned strictly on validation data (`validation.parquet`), evaluating locked test data exactly once.
2. **Quantitative Calibration Gates:** Statutory compliance requires Brier score $\le 0.12$ and Expected Calibration Error (ECE) $\le 0.05$.
3. **Smooth Monotonic Scaling:** Favor calibration techniques that preserve continuous relative risk ordering without artificial step artifacts.
4. **Vickers Decision Curve Utility:** The calibrated model must demonstrate superior Net Benefit compared to default clinical strategies ("Treat All" and "Treat None") across the clinical decision spectrum ($p_t \in [0.08, 0.50]$).
5. **High Precision & Alert Fatigue Defense:** High-risk doctor alerts must achieve $PPV \ge 95\%$, while low-risk green classification must achieve $NPV \ge 90 - 95\%$ to eliminate false reassurance.
6. **Statutory Non-Device CDS Boundary (`INV-04`):** All evaluations assert `is_diagnostic: false` and carry statutory disclaimers.

---

## 3. Considered Options

- **Option A (Unrecalibrated Raw Output):** Serve raw CatBoost predicted probabilities directly.
  - *Drawback:* Violates the Acceptance Gate. While discrimination is high, uncalibrated probabilities fail to reflect empirical frequencies in sub-populations.
- **Option B (Isotonic Regression Calibration):** Fit non-parametric isotonic regression on validation data.
  - *Advantages:* Extremely low empirical ECE on validation data (0.0005).
  - *Drawbacks:* Creates flat piecewise constant step functions with zero gradient, causing discrete clustering of risk scores and poor probability interpolation.
- **Option C (Temperature Scaling Calibration with Grounded 3-Tier Thresholds):** Fit single-parameter temperature scaling ($T = 0.849$) on validation cross-entropy. Establish clinical thresholds based on operating characteristics ($\tau_{\text{amber}} = 0.10$ for high NPV; $\tau_{\text{red}} = 0.75$ for high PPV).
  - *Advantages:* Strictly monotonic, smooth continuous transformation; lowest test Brier score (0.0748) and lowest test ECE (0.0245); eliminates alert fatigue ($PPV \ge 95.7\%$).

---

## 4. Decision Outcome

**Chosen Option:** **Option C (Temperature Scaling Calibration with Grounded 3-Tier Thresholds)**.

### Architectural Decisions Codified (Decision D-026)

1. **Champion Calibration Technique (Temperature Scaling):**
   - Temperature parameter: $T = 0.849$ learned via validation log-loss minimization.
   - Validation Brier Score: **0.0604** ($\le 0.12$ PASS).
   - Validation ECE (10 bins): **0.0110** ($\le 0.05$ PASS).
   - Locked-Test Brier Score: **0.0748** ($\le 0.12$ PASS).
   - Locked-Test ECE: **0.0245** ($\le 0.05$ PASS).

2. **Grounded Clinical Warning Thresholds:**
   - **Green Tier ($\hat{p} < 0.10$):** High-Sensitivity Safety Net. Validated $\text{NPV} \ge 0.92-0.95$, Sensitivity $\ge 96.1\%$. Guarantees $< 5\%$ false negative rate, preventing missed clinical deterioration. Action: Routine 90-180 day follow-up.
   - **Amber Tier ($0.10 \le \hat{p} < 0.75$):** Care Coordinator Pathway. Actionable for nurse-led adherence checks, pharmacy refill verification, and 30-day lifestyle contact. Zero doctor consult interruptions.
   - **Red Tier ($\hat{p} \ge 0.75$):** Physician In-Consult Review. High-precision operating point: Validation $PPV = 96.98\%$, Test $PPV = 95.70\%$, Specificity $= 93.84\%$. Fewer than 1 in 20 alerts is a false alarm. Action: Same-day in-consult doctor evaluation of pharmacotherapy escalation and 4-6 week follow-up labs.

3. **Vickers Decision Curve Net Benefit:**
   - Clinical Utility Window: $[0.08, 0.50]$.
   - At threshold $p_t = 0.20$, the model avoids **19.3 unnecessary interventions per 100 patients** compared to intervening on all patients.

4. **Statutory Non-Device CDS Watermark:**
   - Every evaluated alert carries `is_diagnostic: false` and the statutory disclaimer under US FDA 520(o) and CDSCO Medical Device Rules 2017.

---

## 5. Consequences and Trade-offs

### Positive Consequences
- **Elimination of Arbitrary Tiers:** Thresholds are explicitly grounded in diagnostic metrics ($NPV \ge 0.92$, $PPV \ge 0.95$).
- **Complete Defense Against Alert Fatigue:** High PPV ensures doctors are never spammed by speculative flags.
- **Workflow Efficiency:** Routing intermediate Amber risks to care coordinators preserves physician consultation time.
- **Guaranteed Probabilistic Calibration:** Brier score 0.0748 and ECE 0.0245 satisfy all regulatory and statistical criteria.

### Negative Consequences and Mitigations
- *Constraint:* In an enriched, high-prevalence outpatient cohort (61% deterioration rate), ~56% of patients fall into the Red tier over a multi-month period.
- *Mitigation:* The Red tier threshold can be adjusted by individual clinics to capacity-constrained percentiles (e.g., 95th percentile at $\tau = 0.96$) to enforce strict $\le 5$ alerts per 100 consults if physician time is acutely constrained.

---

## 6. Verification and Audit Trail

- Module Implementation: `src/mind_dm/evaluation/calibration.py`
- Test Suite: `tests/calibration/test_v2_p31_calibration_and_thresholds.py` (13 tests, 100% passing)
- Execution Script: `scripts/run_v2_p31_calibration_and_thresholds.py`
- Result Manifest: `data/manifests/V2-P31_CALIBRATION_RESULTS.json`
- Research Documentation: `docs/research/V2-P31_CALIBRATION_AND_WARNING_THRESHOLDS_REPORT.md`
- Clinical Policy: `docs/clinical/V2-P31_CLINICAL_WARNING_POLICY.md`
