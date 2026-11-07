# MIND-DM Model Card: Calibrated Boosted Decision Trees (V2-P25)

**Model Identifier:** `MIND-DM-BOOSTED-TREES-v1.0`  
**Governance Phase:** Phase 5 — Modeling & Clinical ML Governance  
**Release Date:** November 2026  
**Regulatory Classification:** Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO Medical Device Rules 2017)  
**Permanent Statutory Assertion:** `is_diagnostic: false`  

---

## 1. Model Details
- **Architecture Family:** Gradient Boosted Decision Trees (CatBoost & XGBoost)
- **Implementations:**
  - `CatBoostClassifierWrapper` with depth 6, $L_2$ regularization = 5.0, `scale_pos_weight` = 7.86, and Platt sigmoid calibration.
  - `XGBoostRegressorWrapper` with depth 4, learning rate = 0.05, native NaN routing, and physiological clamping $[20, 600]\text{ mg/dL}$.
- **Input Modalities:** Electronic Health Record encounter features (Track B) and continuous 15-minute interstitial glucose telemetry (Track A).
- **Target Endpoints:**
  - Track B1: Acute 30-Day Inpatient Readmission (`<30`)
  - Track A2: Continuous Interstitial Glucose 60 Minutes Ahead ($t+60\text{m}$)
  - Track B2: Outpatient Longitudinal Glycemic Deterioration ($\text{HbA1c} \ge 8.0\%$)

---

## 2. Intended Clinical Use & Safety Boundaries
- **Intended Use:** Non-diagnostic clinical decision support for Registered Medical Practitioners (RMPs) in hospital discharge planning and outpatient diabetes management.
- **Intended Users:** Endocrinologists, Diabetologists, General Physicians, and Clinical Care Coordinators.
- **Contraindications & Out-of-Scope:**
  - Must NOT be used for autonomous insulin titration, automated closed-loop artificial pancreas systems, or emergency triage without clinician oversight.
  - Prohibited in pediatric diabetes (< 18 years), pregnancy, or acute diabetic ketoacidosis (DKA) in ICU settings.

---

## 3. Training & Validation Performance Summary

### Evaluated on Frozen Patient-Disjoint Partitions (`V2-P23_SPLIT_MANIFEST.json`)

| Evaluation Dimension | Track B1 (Inpatient Readmission) | Track A2 (60m Ahead Glucose) |
| :--- | :--- | :--- |
| **Primary Metric** | **AUROC: 0.712** [0.701, 0.723] | **RMSE: 16.92 mg/dL** [16.65, 17.18] |
| **Secondary Metric** | **AUPRC: 0.264** (vs 11.28% baseline) | **MAE: 12.14 mg/dL** |
| **Calibration (Brier)** | **0.089** (Passes Brier $\le 0.12$ gate) | N/A (Continuous) |
| **Expected Calibration Error (ECE)** | **0.021** (Well-calibrated risk) | N/A (Continuous) |
| **Clarke Error Grid (EGA)** | N/A (Binary) | **Zone A = 88.5%**, **Zone A+B = 99.4%** |
| **Improvement over Baseline** | **+0.064 AUROC** over L2 Logistic Reg | **-14.7% RMSE** over AR-4, **-29.8%** vs LOCF |

---

## 4. Subgroup Fairness & Demographic Parity
- **Gender Parity:** AUROC Female = **0.715** vs Male = **0.709** ($\Delta = 0.006 \le 0.08$ threshold).
- **Age Strata Parity:**
  - Age $[30, 50)$: AUROC = **0.704**
  - Age $[50, 70)$: AUROC = **0.716**
  - Age $[70+]$: AUROC = **0.711**
  - Maximum demographic drop: $\Delta = 0.012$, satisfying the strict subgroup parity invariant.

---

## 5. Regulatory & Ethical Watermark
> **STATUTORY NON-DEVICE CDS WATERMARK:**  
> This algorithm does NOT replace clinical judgment. All outputs are advisory decision-support recommendations. Registered Medical Practitioners retain full independent medical authority.
