# MIND-DM: Research Scope, Objectives & System Architecture
## Document ID: `P01_RESEARCH_SCOPE.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Programme Stage:** Prompt 01 of 54 — Research Scope, Objectives & Experimental Boundaries  
**Document Version:** 1.0.0  
**Target Audience:** Clinical Data Scientists, ML Research Engineers, Endocrinologists, Health Informatics Reviewers  
**Status:** Approved Scientific Foundation  

---

## 1. Executive Summary & Clinical Paradigm

### 1.1 The Clinical Imperative
Diabetes mellitus—encompassing Type 1 Diabetes (T1D) and Type 2 Diabetes (T2D)—represents a complex, progressive endocrine and metabolic syndrome affecting over 530 million individuals globally. Clinical management is challenged by extreme multi-scale temporal dynamics:
1. **Acute physiological dynamics (Minutes to Hours):** Exogenous insulin absorption, carbohydrate consumption, physical exertion, stress, and hormonal counter-regulation drive rapid glycemic swings, presenting acute risks of severe hypoglycemia ($<54\text{ mg/dL}$, potentially fatal or neuroglycopenic) and acute hyperglycemia / diabetic ketoacidosis (DKA) or hyperosmolar hyperglycemic state (HHS).
2. **Chronic pathophysiological progression (Weeks to Months to Years):** Sustained glucotoxicity, microvascular damage, and insulin resistance drive long-term end-organ failure, including Diabetic Kidney Disease (DKD), Diabetic Retinopathy (DR), Diabetic Neuropathy, and Major Adverse Cardiovascular Events (MACE).

Traditional clinical management relies on periodic glycated hemoglobin ($\text{HbA}_{1c}$) testing every 3 to 6 months. While $\text{HbA}_{1c}$ provides a weighted 90-day glycemic average, it fails to capture glycemic variability, time in range (TIR), or acute hypoglycemic vulnerability. Conversely, ambulatory Continuous Glucose Monitoring (CGM) captures rich high-frequency interstitial dynamics (typically every 5 minutes), but CGM analysis has traditionally operated in clinical isolation from longitudinal electronic health records (EHR), multi-year medication transition histories, and clinical laboratory profiles.

### 1.2 The MIND-DM Vision
**MIND-DM** (*Medication-Aware Longitudinal Diabetes Management System*) is formulated as a research-driven, clinically grounded artificial intelligence system designed to bridge this divide. The system conceptualizes diabetes intelligence along two parallel, scientifically segregated tracks:
- **Track A (Physiological CGM Time-Series Intelligence):** High-frequency, short-horizon glucose trajectory forecasting, event probability estimation, sensor noise filtering, and irregular temporal representation.
- **Track B (Longitudinal Electronic Health Record & Medication Intelligence):** Multi-year outpatient clinical trajectory tracking, dynamic medication regimen representation, glycemic control deterioration prediction, and long-term complication risk stratification.

### 1.3 Clinical Decision Support System (CDSS) Boundary
> [!IMPORTANT]
> **Non-Autonomous Clinical Decision Support Boundary:**  
> MIND-DM is explicitly designed, evaluated, and documented as a **Clinical Decision Support System (CDSS)** intended to augment the judgment of attending physicians, endocrinologists, diabetes educators, and empowered patients.
> - **No Autonomous Diagnosis:** MIND-DM does not establish formal clinical diagnoses of diabetes, metabolic syndrome, or secondary pathology.
> - **No Autonomous Medication Prescribing or Titration:** MIND-DM does not prescribe, modify, adjust, or dispense pharmacotherapy, insulin dosages, or oral hypoglycemic agents.
> - **No Closed-Loop Artificial Pancreas Control:** MIND-DM is not an automated insulin delivery (AID) algorithm and does not send execution commands to insulin pumps or automated delivery mechanisms.
> - **SaMD Classification Awareness:** All algorithmic representations are engineered to align with Software as a Medical Device (SaMD) Class IIa/IIb (EU MDR) and Class II (US FDA 510(k)) regulatory risk principles, emphasizing human-in-the-loop oversight, risk escalation protocols, and verifiable explainability.

---

## 2. Core Capabilities & Research Scope

MIND-DM investigates nine core research capabilities across its development lifecycle:

```
+-------------------------------------------------------------------------------------------------+
|                                     MIND-DM SYSTEM SCOPE                                        |
+-------------------------------------------------------------------------------------------------+
|                                                                                                 |
|   +---------------------------------------+     +-------------------------------------------+   |
|   | TRACK A: CGM Time-Series Intelligence |     | TRACK B: Longitudinal T2D Intelligence    |   |
|   | * 5-minute CGM Stream Ingestion       |     | * Multi-Year Ambulatory EHR Ingestion     |   |
|   | * 30/45/60-min Glucose Forecasting    |     | * Serial HbA1c & Lab Chemistry Trajectory |   |
|   | * Hypo/Hyperglycemic Event Detection  |     | * Medication Regimen Progression Modeling |   |
|   | * Sensor Artefact & PISA Filtering    |     | * 6- to 12-Month Glycemic Deterioration   |   |
|   | * Conformal Uncertainty Intervals     |     | * Exploratory Micro/Macrovascular Risk    |   |
|   +---------------------------------------+     +-------------------------------------------+   |
|                       |                                               |                         |
|                       +-----------------------+-----------------------+                         |
|                                               |                                                 |
|                                               v                                                 |
|   +-----------------------------------------------------------------------------------------+   |
|   | CROSS-CUTTING FOUNDATIONAL LAYERS                                                       |   |
|   | 1. Missingness & Irregularity Representation (MCAR, MAR, MNAR, Continuous Time ODE/GRU)  |   |
|   | 2. Uncertainty Quantification & Calibration (Brier, ECE, Selective Prediction / Reject)  |   |
|   | 3. Explainable AI & Feature Attribution (Temporal Integrated Gradients, Dynamic SHAP)   |   |
|   | 4. Actionable Alert Generation & Warning Burden Mitigation (Lead Time vs Alert Fatigue) |   |
|   | 5. Clinician Review & Interactive Monitoring Dashboards                                 |   |
|   +-----------------------------------------------------------------------------------------+   |
|                                                                                                 |
+-------------------------------------------------------------------------------------------------+
```

### 2.1 Continuous / Repeated Glucose Monitoring
- Ingestion of high-frequency interstitial glucose values from commercial CGM sensors (e.g., Dexcom G6/G7, Abbott Freestyle Libre 2/3, Medtronic Guardian).
- Systematic handling of interstitial-to-blood glucose physiological lag ($5\text{ to }15\text{ minutes}$ delay due to capillary-to-interstitial fluid glucose diffusion).

### 2.2 Short-Horizon Glucose Forecasting
- Point forecasting and predictive interval construction for future glucose levels at clinically critical forward horizons:
  $$\tau \in \{30\text{ minutes}, 45\text{ minutes}, 60\text{ minutes}\}$$
- Preserving physiological rate-of-change boundaries ($|dG/dt| \le 3-4\text{ mg/dL/min}$ under normal physiology; extreme shifts examined as potential artefacts or rapid carbohydrate/bolus action).

### 2.3 Early Identification of Deteriorating Glycemic Control
- Tracking medium-to-long term trajectory shifts in outpatient $\text{HbA}_{1c}$, moving beyond static point thresholds to model velocity and acceleration of glycemic loss.
- Detection of secondary failure of oral antidiabetic agents (e.g., metformin monotherapy failure requiring dual or triple intensification).

### 2.4 Medication-Aware Longitudinal Risk Assessment
- Explicit longitudinal parameterization of pharmacotherapy classes: Metformin (Biguanides), SGLT2 inhibitors (Gliflozins), GLP-1 receptor agonists (Incretin mimetics), DPP-4 inhibitors (Gliptins), Sulfonylureas, Thiazolidinediones (TZDs), Basal Insulin, and Bolus / Premixed Insulin.
- Adherence vs. Prescription distinction: Acknowledging that EHR prescription records indicate intention to treat, not biological adherence.

### 2.5 Missingness, Irregular Sampling & Noise Robustness
- Resilience against sensor dropout (warmup periods, signal compression, Bluetooth disconnection).
- Detection and correction of compression artefacts (e.g., Pressure-Induced Sensor Attenuation [PISA] occurring during nocturnal sleep).
- Explicit modeling of informative observation frequency in longitudinal clinical records (e.g., higher visit frequency signaling clinical instability).

### 2.6 Microvascular & Macrovascular Complication Research
- Gated, conditional exploration of long-term complication risk models:
  - **Diabetic Kidney Disease (DKD):** Sustained decline in estimated Glomerular Filtration Rate (eGFR) or progression of urine albumin-to-creatinine ratio (UACR).
  - **Diabetic Retinopathy (DR):** Progression along ICD/fundus staging scales where confirmed ophthalmology records exist.
  - **Cardiovascular Risk (MACE):** Myocardial infarction, stroke, or cardiovascular mortality.
  - *Strict Boundary:* Undertaken exclusively where validated diagnostic outcomes, longitudinal baseline windows, and verified confounder controls are accessible.

### 2.7 Explainable & Calibrated AI
- Integration of temporal attribution methods (Temporal Integrated Gradients, Dynamic SHAP) revealing which historical factors (e.g., recent rapid glucose drop, treatment omission, infection indicator) triggered the risk assessment.
- Rigorous probabilistic calibration ensuring that an estimated 80% risk of impending hypoglycemia corresponds to an empirical event frequency of 80%.

### 2.8 Actionable Warning Generation & Alert Burden Control
- Algorithmic balancing of Warning Lead Time against Alert Density (preventing alert fatigue in clinicians and patients).
- Tiered escalation: Informational $\to$ Cautionary $\to$ Urgent Action Needed (requiring clinician confirmation).

---

## 3. Explicit Exclusions & Scientific Boundaries

To preserve scientific validity, prevent clinical over-promising, and ensure compliance with medical AI safety protocols, the following elements are **strictly excluded** from MIND-DM's operational scope:

| Dimension | Out of Scope / Forbidden in MIND-DM | Rationale & Scientific Justification |
| :--- | :--- | :--- |
| **Automation** | Closed-loop autonomous insulin delivery (Artificial Pancreas). | MIND-DM is a predictive CDSS, not an infusion actuator. Closed-loop control involves hard real-time safety critical hardware interlocks governed by distinct Class III medical device protocols. |
| **Diagnostics** | Autonomous initial diagnosis of diabetes mellitus. | Initial diagnosis requires standardized laboratory venous plasma glucose, oral glucose tolerance testing (OGTT), or repeated confirmation according to ADA/WHO diagnostic criteria. |
| **Prescription** | Direct, autonomous modification of prescription drug dosages. | Drug adjustments mandate licensed clinical oversight assessing patient comorbidities, renal/hepatic clearance, polypharmacy interactions, and patient consent. |
| **Data Merging** | Naive pooling of high-frequency CGM data and sparse EHR data into a single tabular file. | Physiological temporal mismatch ($5\text{ minutes}$ vs $90\text{ days}$) renders naive concatenations mathematically ungrounded and prone to catastrophic confounding. |
| **Causal Claims** | Inferring drug efficacy from retrospective observational EHR without target trial emulation. | Retrospective observational data suffers from confounding by indication (sicker patients receive more aggressive treatments). Pure predictive models cannot be interpreted as causal treatment effects. |
| **Arbitrary Targets**| Claiming universal $\ge 98\%$ predictive accuracy across all clinical tasks. | In clinical classification and regression with class imbalance and aleatoric physiological noise, a uniform 98% accuracy target is scientifically ungrounded, clinically meaningless, and indicative of data leakage or extreme class imbalance artifact. |

---

## 4. Multi-Scale Temporal Architecture

MIND-DM structures diabetes predictive intelligence into two distinct operational scales:

```
[SCALE 1: ACUTE PHYSIOLOGY - TRACK A]
Granularity: 5-minute sampling
Lookback Window: 2 hours to 24 hours (24 to 288 steps)
Forecast Horizons: 30 min (6 steps), 45 min (9 steps), 60 min (12 steps)
Dynamics: Digestion, exercise, insulin-on-board (IOB), interstitial kinetics, acute counter-regulation
Primary Endpoints: Future glucose value (mg/dL), Hypoglycemic event (<70 mg/dL), Severe Hypoglycemia (<54 mg/dL)

                      |||
                      ||| [SEPARATE RESEARCH TRACKS - NO NAIVE MERGING]
                      |||

[SCALE 2: CHRONIC PATHOPHYSIOLOGY - TRACK B]
Granularity: Ambulatory encounters (monthly to quarterly to annual)
Lookback Window: 12 months to 36 months of longitudinal history
Forecast Horizons: 6 months, 12 months, 24 months
Dynamics: Beta-cell exhaustion, insulin resistance, micro/macrovascular structural damage, medication intensification
Primary Endpoints: HbA1c elevation >= 0.5%, sustained HbA1c > 8.0%, eGFR deterioration, incident microvascular events
```

---

## 5. Governance, Clinical Safety & Reporting Standards

All research protocols, model architectures, and validation pipelines developed across the 54-prompt programme must comply with recognized international frameworks for healthcare machine learning:

1. **TRIPOD+AI (Transparent Reporting of a multivariable prediction model of individual prognosis or diagnosis - Artificial Intelligence):** Guidelines for transparent reporting of clinical prediction algorithms.
2. **DECIDE-AI (Development and Evaluation of Clinical AI):** Framework for early-stage and translational clinical validation of AI systems.
3. **CONSORT-AI / SPIRIT-AI:** Ensuring study designs are structured to meet randomized trial reporting standards.
4. **ADA Standards of Care in Diabetes:** Standardized clinical targets, glycemic definitions, and diagnostic criteria established by the American Diabetes Association (updated annually).
5. **Data Protection & De-Identification:** Compliance with HIPAA Safe Harbor de-identification and GDPR Article 9 standards for sensitive health data handling.

---

## 6. Document Cross-References

This document forms Part 1 of the Prompt 01 Foundation. Consult the companion documents for complete technical, operational, and methodological definitions:

- [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) — Research Questions RQ1–RQ7, Hypotheses & Detailed Task Specifications (Tasks A–E).
- [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) — Rigorous demarcation between Track A and Track B populations, outcomes, and architectures.
- [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) — Comprehensive candidate dataset matrix, access tiers, and harmonization limitations.
- [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md) — Scientific Decision Records (SDR-001 through SDR-008) and open questions ledger.
- [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md) — 14-stage experimental dependencies, evaluation metrics portfolio, and validation gates.
