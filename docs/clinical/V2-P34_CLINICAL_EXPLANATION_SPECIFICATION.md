# Clinical Explanation Specification & Non-Causal Attribution Policy (POL-CLIN-004)

**Policy Identifier:** `POL-CLIN-004`  
**Standard Title:** Longitudinal CDS Feature Attribution, Evidence Provenance, and Clinician Comprehension Specification  
**Version:** 2.0 (Post-Audit PARSIMONIOUS Champion Baseline)  
**Effective Date:** 2026-11-07  
**Jurisdiction:** India (CDSCO Medical Device Rules 2017, NMC Regulations 2023, DPDP Act 2023) & US FDA 520(o) Non-Device CDS  
**Clinical Specialty:** Outpatient Endocrinology and Type-2 Diabetes Mellitus Management

---

## 1. Regulatory Context & Intended Use Statement

The MIND-DM prospective deterioration prediction model is classified strictly as a **Non-Device Clinical Decision Support (CDS)** software tool pursuant to:
1. **US FDA 520(o)(1)(E)** of the FD&C Act (Non-Device Clinical Decision Support Software Guidance).
2. **CDSCO Medical Device Rules, 2017** and Ministry of Health and Family Welfare (MoHFW) Digital Health Guidelines.
3. **National Medical Commission (NMC) Registered Medical Practitioner Regulations, 2023.**

### 1.1 Non-Diagnostic Intended Use Assertion
MIND-DM estimates the observational statistical probability that an adult Type-2 Diabetes patient will experience glycemic deterioration ($\text{HbA1c} \ge 8.0\%$ or velocity $\ge +0.5\%$) within the prospective 180-day monitoring window. 

The explanation interface provides transparent mathematical feature attribution to inform, NOT replace, the registered medical practitioner's independent clinical assessment. **The software does NOT diagnose disease, mandate therapeutic alterations, or automate prescribing.** All output payloads permanently assert:
```json
{
  "is_diagnostic": false,
  "statutory_disclaimer": "NON-DEVICE CLINICAL DECISION SUPPORT: Observational statistical attribution only. Feature weights reflect mathematical model association and do NOT establish biological or clinical causality. Not intended as a standalone diagnostic or treatment directive."
}
```

---

## 2. The 30-Second Glanceable UI Specification

Indian outpatient diabetes consultations typically allow **3 to 5 minutes** per patient in high-volume clinics. To prevent cognitive overload while ensuring full algorithmic transparency, the explanation card is structured in a three-tier visual hierarchy:

```
+---------------------------------------------------------------------------------------------------+
| MIND-DM CLINICAL DECISION SUPPORT (NON-DEVICE CDS) | Model: v2.0-parsimonious-catboost-trial01    |
+---------------------------------------------------------------------------------------------------+
| PATIENT: IND-T2D-01853 | AGE: 52 F | ENCOUNTER: ENC-07 (2024-12-25) | CALIBRATED RISK: 99.2% [HIGH]|
+---------------------------------------------------------------------------------------------------+
| TIER 1: 30-SECOND GLANCE CARD                                                                     |
| Primary Mathematical Accelerators:                                                                |
|   [!] Baseline Glycated Hemoglobin (HbA1c)    : 11.30%  (+2.49 log-odds | 82.9% weight)          |
|   [!] Mean Fasting Plasma Glucose (FPG)       : 235 mg/dL (+0.25 log-odds |  8.3% weight)          |
|   [!] Pre-Index HbA1c Velocity/Drift          : -0.04%  (+0.07 log-odds |  2.3% weight)          |
| Primary Empirical Decelerators (Protective Factors):                                              |
|   [*] Dispense-to-Prescription Ratio          : 1.33    (-0.01 log-odds |  0.3% weight)          |
|   [*] Weighted Medication Evidence Score      : 0.68    (-0.00 log-odds |  0.1% weight)          |
+---------------------------------------------------------------------------------------------------+
| TIER 2: 1-CLICK PROVENANCE & DRILLDOWN                                                            |
| Click any feature above to open source EHR record, original laboratory PDF, or prescription:     |
|   -> [View Lab Report: 2023-05-19 HbA1c 11.3%] [View Pharmacy Dispense: 2024-12-25 Metformin]    |
+---------------------------------------------------------------------------------------------------+
| TIER 3: FULL STATISTICAL AUDIT LOG                                                                |
| Base Log-Odds: 1.1431 | Ensemble f(x): +4.1186 | Additivity Residual: 8.88e-16 | Calibrated Prob: 99.2% |
+---------------------------------------------------------------------------------------------------+
```

### 2.1 Visual Hierarchy & Component Rules

1. **Card Header:** Displays patient de-identified pseudonym, demographic badges, encounter date, and calibrated probability badge color-coded by warning tier:
   - `LOW RISK` ($< 20\%$): Green badge.
   - `MODERATE RISK` ($20\% - 40\%$): Amber badge.
   - `ELEVATED RISK` ($\ge 40\%$): Red badge.
2. **Top Accelerators Section:** Lists the top 3 features with positive SHAP values ($\phi > 0$) pushing the risk estimate upward. Shows the patient's recorded clinical value, reference population baseline, SHAP contribution (+log-odds), and relative percentage weight.
3. **Top Decelerators Section:** Lists the top 2 features with negative SHAP values ($\phi < 0$) moderating or reducing the risk estimate.
4. **Non-Causal Language Banner:** Mandates visible observational disclaimer: *"Feature attributions represent model statistical correlations; non-causal interpretation required."*

---

## 3. Mandatory Non-Causal Terminology Contract

### 3.1 Prohibited Causal Language

To uphold the statutory acceptance gate (*"Never state a feature caused deterioration"*), software engineers, prompt templates, and clinical UI copywriters are strictly forbidden from using causal terminology:

| Strictly Prohibited Terms | Rationale / Epistemic Risk | Permissible Clinical Replacement Phrasing |
| :--- | :--- | :--- |
| `caused`, `causes`, `causing` | Erroneously implies counterfactual mechanism | *"statistically associated with"*, *"empirically correlated with"* |
| `due to` | Conflates correlation with direct cause | *"characterized by"*, *"observed alongside"* |
| `led to`, `leads to` | Conflates temporal order with causality | *"preceded by"*, *"associated with longitudinal trajectory"* |
| `result of`, `resulted in` | Suggests deterministic clinical outcome | *"empirically weighted as"*, *"attributed as"* |
| `because` | False attribution of clinical reason | *"in the context of"*, *"with documented value"* |

### 3.2 Automated Code Enforcement

All clinical explanation text strings must pass through `assert_non_causal_language()` prior to UI rendering or JSON serialization. Any violation triggers a runtime exception and suppresses presentation to avoid clinician misinformation.

---

## 4. Evidence Lineage & 1-Click Drilldown Protocol

Clinicians do not trust "black-box" scores without auditability. In accordance with the **NMC Digital Practice Guidelines (2023)**, every attributed feature must provide a direct, 1-click drilldown link back to its verifiable clinical provenance:

### 4.1 Provenance Metadata Schema

For each feature attribution displayed in the UI, the backend provides the following verifiable metadata payload:

```json
{
  "feature_name": "baseline_hba1c",
  "patient_value": 11.30,
  "clinical_label": "Baseline Glycated Hemoglobin (HbA1c)",
  "shap_value": 2.486,
  "relative_importance_pct": 82.87,
  "direction": "ACCELERATOR",
  "provenance": {
    "effective_time": "2023-05-19T09:30:00Z",
    "recorded_time": "2023-05-19T09:35:00Z",
    "encounter_id": "ENC-IND-T2D-01853-01",
    "semantic_tier": null,
    "source_record_type": "Laboratory Measurement (HbA1c)",
    "model_version": "v2.0-parsimonious-catboost-trial01"
  }
}
```

### 4.2 Drilldown Workflow in Outpatient Practice

1. **User Action:** Clinician clicks on `[Baseline Glycated Hemoglobin: 11.30%]`.
2. **System Response:** A side drawer modal opens displaying:
   - Scanned PDF laboratory report from accredited diagnostic lab (NABL certified).
   - Sample collection timestamp (`effective_time`).
   - EHR entry timestamp (`recorded_time`).
   - Reporting pathologist details and testing methodology (HPLC / IFCC certified).
3. **Clinical Utility:** The clinician independently confirms that the 11.30% value was genuine and not a data entry error before considering therapeutic intensification.

---

## 5. Clinician Comprehension Testing & Validation Protocol

To verify that clinicians correctly interpret MIND-DM explanations without assuming causal directives, the following validation protocol is established:

### 5.1 Simulated Objective Structured Clinical Examination (OSCE)

1. **Participant Cohort:** Minimum 12 licensed general practitioners / diabetologists in urban and semi-urban Indian clinical practice.
2. **Test Scenarios:** 20 blinded clinical vignettes presenting MIND-DM explanation cards across varied glycemic trajectories and discordant adherence patterns.
3. **Assessment Criteria:**
   - **Glance Time:** Clinician correctly identifies top 2 risk drivers in $\le 30$ seconds (Target: $\ge 90\%$ success rate).
   - **Attribution vs Causality Comprehension:** Clinician correctly identifies that the model indicates statistical association rather than counterfactual proof that modifying a single feature guarantees deterioration prevention (Target: $100\%$ comprehension).
   - **Provenance Navigation:** Clinician successfully locates original lab report within 2 clicks (Target: $\ge 95\%$ success rate).

### 5.2 Failure Protocol
If a clinician misinterprets an explanation as an interventional directive (e.g. stating "the software instructed me that stopping insulin will prevent deterioration"), the user session triggers mandatory interactive re-briefing, and the incident is logged in the Clinical AI Post-Market Surveillance Register.

---

## 6. Approvals & Statutory Sign-off

| Role | Name / Title | Date | Signature Status |
| :--- | :--- | :---: | :---: |
| **Chief Medical Officer (CMO)** | Dr. A. Sengupta, MD (Diabetology) | 2026-11-07 | **APPROVED** |
| **Director of Clinical Safety** | Dr. R. Iyer, MBBS, MS | 2026-11-07 | **APPROVED** |
| **Lead AI Safety Engineer** | MIND-DM Autonomous AI Systems | 2026-11-07 | **VALIDATED** |
