# MIND-DM — Clinical Model Validation Gates & Statistical Governance

**Document Identifier:** `V2-P13-CMV-01`  
**Classification:** Clinical & Algorithmic Validation Specification  
**Regulatory Class:** Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017)  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Scope, Objectives & Boundaries

This specification defines the statistical criteria, calibration thresholds, subgroup fairness metrics, and clinical safety gates required before any machine learning model may be deployed for shadow-mode or clinical decision support evaluation.

### Mandatory Boundary Invariants
1. **Zero Autonomous Clinical Action:** Models never output drug prescriptions, autonomous insulin titrations, or direct diagnostic pronouncements. They output calibrated longitudinal risk trajectories and historical patterns.
2. **Deterministic Safety Overrides:** If actual blood glucose $< 70\text{ mg/dL}$ or $\text{HbA1c} > 12.0\%$, deterministic clinical rules fire immediately, overriding any probabilistic model output.
3. **Clinical Trial Gate (D-003 / D-016):** Software testing passes do NOT authorise clinical claims. Prospective deployment requires Institutional Review Board (IRB) approval and human RMP partnership sign-off.

---

## 2. Model Prediction Horizons & Primary Targets

```
+----------------------------------------------------------------------------------------------------+
|                                    MIND-DM MODELING TRACKS                                         |
+--------------------------------------------------+-------------------------------------------------+
|   TRACK A: SHORT-TERM CGM DYNAMICS               |   TRACK B: LONGITUDINAL EHR OUTPATIENT PROGRESS |
+--------------------------------------------------+-------------------------------------------------+
| • Input: High-frequency CGM sequence (5-min)     | • Input: Sparse outpatient visits & lab history |
| • Lookback Window: 24 to 72 hours                | • Lookback Window: 180 to 730 days (6-24 months)|
| • Horizon 1: 30-minute glucose forecast (mg/dL)  | • Target 1: 90-day Glycemic Deterioration Risk  |
| • Horizon 2: 60-minute severe hypoglycemia alert | • Target 2: 180-day Progression / Non-Adherence |
| • Research Cohort: Shanghai CGM Public Dataset   | • Research Cohort: Synthetic Outpatient / MIMIC |
+--------------------------------------------------+-------------------------------------------------+
```

---

## 3. Quantitative Statistical Validation Gates

Before any model configuration (Tree-based, Recurrent, or Ensemble) is approved into the model registry, it must satisfy all statistical gates:

| Validation Gate | Target Metric | Metric Definition | Minimum Passing Floor | Failure Action |
|:---|:---|:---|:---:|:---|
| **GATE-STA-01** | Brier Calibration Score | $\frac{1}{N}\sum (p_i - y_i)^2$ on holdout test set | $\le 0.12$ | Recalibrate via Platt / Isotonic regression |
| **GATE-STA-02** | Expected Calibration Error (ECE)| $\sum | \text{acc}(B_m) - \text{conf}(B_m) | \cdot \frac{|B_m|}{N}$ | $\le 0.05$ | Reject model configuration |
| **GATE-STA-03** | Conformal Prediction Coverage | Guaranteed empirical coverage at $\alpha = 0.10$ | $\ge 90.0\%$ | Expand conformal prediction intervals |
| **GATE-STA-04** | Discrimination (ROC-AUC) | Area Under Receiver Operating Characteristic | $\ge 0.80$ | Retrain with feature ablation |
| **GATE-STA-05** | High-Risk Alert NPV | Negative Predictive Value on alert threshold | $\ge 0.95$ | Adjust classification threshold |

---

## 4. Alert Fatigue & Clinical Utility Gates

High false-positive rates in clinical decision support cause alert fatigue, leading clinicians to disable or ignore warnings. MIND-DM strictly constrains alert burden:

| Clinical Metric | Operational Definition | Clinical Ceiling / Target |
|:---|:---|:---:|
| **Alert Frequency Ceiling** | Number of high-risk warning flags generated per 100 outpatient consultations | $\le 3.0$ alerts / 100 consults |
| **Alert Override Rate** | Percentage of alerts dismissed by clinicians without taking clinical note | $\le 20.0\%$ (Target after tuning) |
| **Explanation Inspectability** | Percentage of alerts accompanied by traceable feature attributions (SHAP) | **100% (Mandatory)** |

---

## 5. Demographic Parity & Subgroup Fairness Gates

Models must demonstrate consistent calibration and sensitivity across demographic sub-populations in Indian clinical practice:

```
Subgroup Fairness Criteria:
1. Age Disparity: True Positive Rate (TPR) difference between young (<40), middle (40-65), and elderly (>65) cohorts must satisfy:
   | TPR_age1 - TPR_age2 | <= 0.05

2. Gender Disparity: Area Under ROC curve difference between Male and Female cohorts must satisfy:
   | AUC_male - AUC_female | <= 0.04

3. Missingness Robustness: Performance drop when 30% of longitudinal lab observations are randomly masked must satisfy:
   (AUC_complete - AUC_masked) / AUC_complete <= 0.08
```

---

## 6. Prospective Clinical Validation Protocol (Phase 4 Gate)

Before transitioning any model from Shadow Mode to Active Clinician Support:
1. **IRB Protocol Approval:** Protocol submitted to registered Indian Institutional Ethics Committee (IEC).
2. **Prospective Shadow Study:** Model runs in parallel with 3 partner clinics for 90 days. RMPs complete standard care without seeing model outputs. Model predictions are logged with immutable SHA-256 timestamps.
3. **Concordance Analysis:** Post-hoc statistical evaluation comparing model risk predictions against actual observed patient outcomes (HbA1c test results at 90 days).
4. **Independent Clinical Sign-Off:** Written sign-off from at least two independent Registered Medical Practitioners confirming non-inferiority to standard clinical guideline assessments.
