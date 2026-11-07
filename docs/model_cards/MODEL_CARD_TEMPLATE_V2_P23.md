# MIND-DM Clinical Model Card Template (V2-P23)

**Document Standard:** Mitchell et al. (2019) adapted for Non-Device Clinical Decision Support (US FDA 520(o) & CDSCO Medical Device Rules 2017)  
**Governance Phase:** Phase 5 — Modeling & Clinical ML Governance  

---

## 1. Model Details
- **Model Name & Identifier:** `[e.g., MIND-DM-GBDT-INPATIENT-v1.0]`
- **Model Version & Release Date:** `[e.g., v1.0, November 2026]`
- **Model Architecture / Family:** `[e.g., CatBoostClassifier with Depth=6, L2 Regularization=3.0]`
- **Developers / Organizations:** MIND-DM Autonomous Clinical Engineering Consortium
- **License:** CC BY 4.0 / Proprietary Clinical Weights
- **Model Card Version:** 1.0 (Frozen under V2-P23)

---

## 2. Intended Use & Clinical Scope
- **Primary Intended Use:** Provides non-diagnostic longitudinal risk scoring and glycemic trajectory forecasts to Registered Medical Practitioners (RMPs) during outpatient consultations.
- **Intended User:** Licensed Endocrinologists, Diabetologists, General Physicians, and Diabetes Nurse Educators.
- **Out-of-Scope & Contraindications:**
  - **Not a Diagnostic Device:** Does NOT autonomously diagnose diabetes mellitus or acute complications.
  - **No Autonomous Therapeutics:** Prohibited from executing automated closed-loop insulin delivery, dose modifications, or unreviewed prescription issuance.
  - **Prohibited Populations:** Pediatric diabetes (< 18 years), gestational diabetes, and active hyperosmolar hyperglycemic state (HHS) / diabetic ketoacidosis (DKA) in ICU settings.

---

## 3. Training & Evaluation Datasets
- **Training Cohort:** `[e.g., UCI 130 Inpatient Diabetes Cohort / Synthetic Indian Outpatient Cohort]`
- **Split Strategy:** Grouped Patient-Level Chronological Split (70% Train, 15% Validation, 15% Test) with master seed `42`.
- **Pre-Processing Fit Boundary:** Scalers, one-hot encoders, and missingness imputers fit *exclusively* on the Train fold.
- **Distinct Patient Counts:**
  - Train: `[N patients]`
  - Validation: `[N patients]`
  - Test: `[N patients]`

---

## 4. Quantitative Performance Metrics
- **Discrimination:**
  - AUROC: `[Value (95% CI)]`
  - AUPRC: `[Value (95% CI)]`
- **Calibration:**
  - Brier Score: `[Value <= 0.12]`
  - Expected Calibration Error (ECE): `[Value <= 0.05]`
- **Continuous Telemetry (Track A only):**
  - RMSE / MAE: `[Values in mg/dL]`
  - Clarke Error Grid: Zone A (`[%]`), Zone A+B (`[%]`)

---

## 5. Subgroup Fairness & Demographic Parity
- **Gender Parity:** AUROC evaluated across Female and Male cohorts.
- **Age Strata Parity:** AUROC evaluated across $[0, 30), [30, 50), [50, 70), [70+]$.
- **Fairness Delta:** Maximum allowable AUROC degradation across any demographic stratum: $\Delta \le 0.08$.

---

## 6. Ethical, Clinical & Regulatory Disclaimers
> **STATUTORY NON-DEVICE CDS WATERMARK:**  
> This algorithm is a Non-Device Clinical Decision Support system under US FDA Section 520(o)(1)(E) and CDSCO Medical Device Rules 2017. All predictions carry the permanent flag `is_diagnostic: false`. Registered Medical Practitioners retain full independent clinical authority.
