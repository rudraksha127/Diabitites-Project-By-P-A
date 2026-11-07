# MIND-DM Research Study: Conformal Prediction, Epistemic Uncertainty & Algorithmic Abstention (V2-P32)

**Phase:** Phase 5 — Modeling & Clinical ML Governance  
**Author:** Lead ML Researcher, Lead Systems Architect, Clinical Safety Lead  
**Status:** COMPLETE & FROZEN  
**Date:** November 2026  
**Cohort:** `SYNTH_INDIA_T2D` (Frozen 70/15/15 Patient-Disjoint Partitions, Seed 42)  
**Associated ADR:** `docs/adr/ADR-016_DATA_SUFFICIENCY_AND_ABSTENTION_ARCHITECTURE.md` (Decision D-027)  
**Requirement Reference:** `REQ-ML-010`  
**Statutory Notice:** Non-Device CDS under US FDA 520(o) and CDSCO Medical Device Rules 2017 (`is_diagnostic: false`).  

---

## 1. Executive Summary & Clinical Problem Statement

Clinical decision support systems in diabetes care frequently fail due to **false precision**—providing point risk scores without uncertainty bounds, or evaluating patients whose historical records are too sparse or stale to support valid prospective inferences.

Under Prompt `V2-P32`, MIND-DM enforces a multi-layer uncertainty and abstention architecture to satisfy the statutory Acceptance Gate:
> *"No false precision; system suppresses/qualifies output when evidence is insufficient or stale."*

### Key Research Findings
1. **Split Conformal Prediction Coverage (`GATE-STA-03`):** Calibrating non-conformity scores on validation data yields a conformal threshold $\hat{q} = 0.4070$. Evaluated on the locked test partition ($N = 750$), empirical coverage is **91.60%** (exceeding the statutory $\ge 90.0\%$ threshold at $\alpha = 0.10$).
2. **High Informational Efficiency:** **97.60%** of test patients receive definitive singleton prediction sets ($\{1\}$ or $\{0\}$), while **2.40%** fall into the epistemically uncertain boundary zone ($\{0, 1\}$), where neither class can be excluded with 90% confidence.
3. **Data Sufficiency Bounds (`BR-CDS-003`):** 100% of sparse patients ($< 2$ visits), stale records ($> 18$ months), and missing baseline lab profiles are deterministically intercepted and abstained, displaying neutral longitudinal timelines and preventing erroneous clinical escalation.
4. **Out-of-Distribution (OOD) Protection:** Physiological boundary auditing successfully catches extreme laboratory artifacts (e.g., HbA1c $19.5\%$ or fasting glucose $> 500\text{ mg/dL}$), converting alert states to qualified clinical reviews.

---

## 2. Split Conformal Classification Methodology

Following Angelopoulos & Bates (2021) and Vovk et al. (2005), Split Conformal Prediction was implemented on calibrated temperature-scaled probabilities:

1. **Calibration Set ($N_{\text{cal}} = 750$ Validation Patients):**
   - Non-conformity score for true label $y_i \in \{0, 1\}$:
     $$s_i = 1 - \hat{p}(y_i \mid x_i)$$
   - Quantile calculation at confidence level $1 - \alpha = 0.90$ ($\alpha = 0.10$):
     $$\hat{q} = \text{Quantile}\left( s_1, \dots, s_{N_{\text{cal}}}; \frac{\lceil (N_{\text{cal}} + 1)(1 - \alpha) \rceil}{N_{\text{cal}}} \right) = 0.4070$$

2. **Prediction Set Formulation for New Patient $X$:**
   $$C(X) = \{ y \in \{0, 1\} : \hat{p}(y \mid X) \ge 1 - \hat{q} \}$$
   - Where $1 - \hat{q} = 1 - 0.4070 = 0.5930$.
   - **Singleton $\{1\}$:** Patient risk $\hat{p} \ge 0.5930$ (Definite Deterioration at 90% confidence).
   - **Singleton $\{0\}$:** Patient risk $1 - \hat{p} \ge 0.5930 \iff \hat{p} \le 0.4070$ (Definite Stable Control).
   - **Doubleton $\{0, 1\}$:** When $0.4070 < \hat{p} < 0.5930$, neither class satisfies individual inclusion threshold; assigned $\{0, 1\}$ representing epistemic ambiguity.
   - **Empty Set Regularization:** Avoids empty sets by designating the borderline zone as $\{0, 1\}$, preserving continuous patient safety.

### Conformal Prediction Benchmark Results (Locked Test Split, $N = 750$)

| Conformal Metric | Theoretical Target | Empirical Test Result | Gate Compliance |
|:---|:---:|:---:|:---:|
| **Significance Level ($\alpha$)** | 0.10 | 0.10 | Confirmed |
| **Target Marginal Coverage** | $\ge 90.0\%$ | **91.60%** (687 / 750 covered) | **PASS (`GATE-STA-03`)** |
| **Conformal Quantile ($\hat{q}$)** | Finite-sample quantile | **0.4070** | Computed |
| **Average Prediction Set Size** | $\approx 1.0$ (Ideal: singleton) | **1.024 labels** | Optimal |
| **Singleton Rate** | Maximize | **97.60%** (732 patients) | High Confidence |
| **Epistemically Uncertain (Doubletons)** | Minimize | **2.40%** (18 patients) | Borderline Risk |
| **Empty Sets** | 0.0% (Forbidden) | **0.00%** (0 patients) | Preserved |

---

## 3. Minimum Longitudinal Data Sufficiency Verification (`BR-CDS-003`)

The `DataSufficiencyEngine` was stress-tested across 5 distinct synthetic patient profiles:

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                              DATA SUFFICIENCY AUDIT RESULTS                                            │
├─────────────────────────────────────────┬────────┬──────────┬──────────┬────────────┬──────────────────┤
│ Scenario Description                    │ Visits │ Span (d) │ Recency  │ Sufficient │ Output Action    │
├─────────────────────────────────────────┼────────┼──────────┼──────────┼────────────┼──────────────────┤
│ 1. Standard Longitudinal Patient        │   4    │  180.0   │  45.0 d  │   TRUE     │ Full Evaluation  │
│ 2. Sparse Patient (< 2 visits)          │   1    │    0.0   │  30.0 d  │   FALSE    │ ABSTAINED_SPARSE │
│ 3. Stale Data Patient (> 18 mo / 540 d) │   3    │  365.0   │ 600.0 d  │   FALSE    │ ABSTAINED_STALE  │
│ 4. Insufficient Span (< 60 d baseline)  │   2    │   20.0   │  15.0 d  │   FALSE    │ ABSTAINED_SPAN   │
│ 5. Missing Critical Lab (No HbA1c)      │   3    │  200.0   │  30.0 d  │   FALSE    │ ABSTAINED_MISSING│
└─────────────────────────────────────────┴────────┴──────────┴──────────┴────────────┴──────────────────┘
```

**Outcome:** 100% deterministic interception. Patients with sparse histories or stale records are completely shielded from spurious machine learning outputs.

---

## 4. Out-of-Distribution (OOD) Physiological Boundary Audits

Physiological boundary checks were stress-tested against severe biological anomalies:

1. **Normal Patient:** Age 55, HbA1c 7.8%, Glucose 135 mg/dL $\rightarrow$ `is_ood = False`.
2. **Extreme HbA1c Artifact:** HbA1c $19.5\%$ ($> 16.5\%$ boundary) $\rightarrow$ `is_ood = True` (`Extreme feature baseline_hba1c=19.5 violates valid clinical boundary [4.0, 16.5]`).
3. **Extreme Age Outlier:** Age 105 ($> 95$ boundary) $\rightarrow$ `is_ood = True`.
4. **Extreme Hyperglycemia:** Glucose 550 mg/dL ($> 450$ boundary) $\rightarrow$ `is_ood = True`.

When an OOD anomaly is flagged, the delivery status is converted to `QUALIFIED_OOD`, advising the clinician to verify specimen integrity and check for analytical interference.

---

## 5. Master Delivery Status Distribution on Locked Test Cohort

Evaluated across the entire locked test partition ($N = 750$ patients):

```mermaid
pie title MIND-DM Locked Test Delivery Status Distribution
    "EVALUATED (Singleton 90% Confidence)" : 732
    "QUALIFIED_UNCERTAIN (Doubleton {0, 1})" : 18
    "ABSTAINED (Sparse / Stale Data)" : 0
```

- **EVALUATED (High Confidence):** **732 patients (97.60%)** receive definitive clinical stratification into Green, Amber, or Red tiers with guaranteed conformal intervals.
- **QUALIFIED_UNCERTAIN (Ambiguity):** **18 patients (2.40%)** with calibrated probabilities between 40.7% and 59.3% are explicitly presented with doubleton conformal intervals $\{0, 1\}$, highlighting statistical borderline risk.
- **ABSTAINED / OOD:** **0 patients (0.00%)** in the curated research test split, but deterministically intercepted in stress fixtures.

---

## 6. Audit Trail & Evidence Manifest

- Study Manifest: `data/manifests/V2-P32_ABSTENTION_RESULTS.json`
- Test Suite: `tests/uncertainty/test_v2_p32_uncertainty_and_abstention.py` (17 tests, 100% passing)
- Clinical Policy: `docs/clinical/V2-P32_MINIMUM_DATA_SUFFICIENCY_POLICY.md` (`POL-CLIN-002`)
- Architecture Decision Record: `docs/adr/ADR-016_DATA_SUFFICIENCY_AND_ABSTENTION_ARCHITECTURE.md`
