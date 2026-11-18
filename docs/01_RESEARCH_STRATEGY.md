# MIND-DM: Master Research Strategy & Clinical Problem Formulation (DOC-01)

**Standard:** STROBE-ML, TRIPOD+AI, and CDSCO/FDA Non-Device Clinical Decision Support (CDS)  
**Target Disease Cohort:** Adult Type 2 Diabetes Mellitus (T2DM)  
**Classification:** Non-Device Clinical Decision Support Software (21 U.S.C. § 360j(o)(1)(E) & MDR 2017)  
**System Status:** Retrospective Research & Observational In-Silico Evaluation  

---

## 1. Executive Summary & Clinical Context

Diabetes mellitus represents a global public health crisis characterized by chronic dysglycemia and elevated risks of multi-organ microvascular (retinopathy, nephropathy, neuropathy) and macrovascular (coronary artery disease, stroke, peripheral vascular disease) complications. In clinical practice, routine diabetes management is hampered by significant friction:

1. **Episodic and Fragmented Data:** Outpatient clinical reviews typically occur every 3 to 6 months based on episodic Glycated Hemoglobin ($\text{HbA}_{1\text{c}}$) and sparse self-monitored blood glucose (SMBG) records. This fails to capture high-frequency glycemic volatility, nocturnal hypoglycemia, or postprandial surges.
2. **Context-Free Glycemic Interpretation:** Existing tools often display glucose values in isolation, devoid of concurrent medication event context, longitudinal adherence patterns, or sensor noise degradation.
3. **Reactive Rather than Preventive Care:** Clinical interventions are predominantly initiated *after* sustained target failure ($\text{HbA}_{1\text{c}} > 8.0\%$) or acute complications occur, rather than during early glycemic drift or emerging medication resistance.

**MIND-DM** (*Medication-Aware Longitudinal Diabetes Management*) addresses these fundamental gaps by pioneering an evidence-backed, medication-aware analytical architecture. MIND-DM treats glucose observations not as isolated scalar values, but as time-dependent physiological trajectories contextualized by medication lifecycle events, data quality indicators, and calibrated predictive uncertainty.

---

## 2. The Five Core Research Objectives (O1–O5)

The MIND-DM research program is systematically structured around five interdependent scientific objectives:

```mermaid
flowchart TD
    O1["O1: Medication & Longitudinal Monitoring\n(Canonical Ledger, Lifecycle & Adherence)"]
    O2["O2: Data Quality & Irregularity Handling\n(Sensor Noise, PISA, Missingness & Decay)"]
    O3["O3: Medication Response Pattern Recognition\n(Pre/Post Windows, Inflection & Association)"]
    O4["O4: Near-Term Risk Escalation Prediction\n(Calibrated ML, Boosting & Conformal Bounds)"]
    O5["O5: Clinician-Led Decision-Awareness\n(8-Section Workspace, SHAP Attribution & Human Agency)"]

    O1 --> O3
    O2 --> O3
    O2 --> O4
    O3 --> O4
    O4 --> O5
    O1 --> O5
```

### Objective 1: Joint Medication and Longitudinal Health Monitoring (O1)
- **Primary Research Question:** *How can heterogeneous medication events across diverse lifecycle states (prescription, pharmacy dispensing, patient self-report, and verified device ingestion) be canonically unified with longitudinal clinical observations to track therapy continuity?*
- **Scope & Novelty:** Distinguishes the evidential weight of prescriptions versus dispensing claims and self-reports. Computes validated longitudinal adherence indices—Medication Possession Ratio (MPR) and Proportion of Days Covered (PDC)—and builds explicit "medication change signatures" (titration, switch, add-on, discontinuation).

### Objective 2: Handling Irregular, Noisy, and Missing Clinical Data (O2)
- **Primary Research Question:** *How can machine learning pipelines handle non-random missingness, irregular observation intervals ($\Delta t$), sensor calibration drift, and Pressure-Induced Sensor Attenuation (PISA) artifacts without silently corrupting clinical inferences?*
- **Scope & Novelty:** Replaces destructive global imputation with informative missingness encoding. Incorporates observation indicators ($M_t$), elapsed time since last observation ($\Delta t$), and physiological anomaly filters to compute an instantaneous Data Quality Index (DQI), safely abstaining when input data is clinically insufficient.

### Objective 3: Early Patterns of Poor or Uncertain Medication Response (O3)
- **Primary Research Question:** *Which early longitudinal glycemic trajectory shifts around a medication event indicate treatment non-response or failure, and how can they be reported without implying false causality?*
- **Scope & Novelty:** Implements pre- and post-intervention observation windows ($[-90\text{d}, 0]$ vs $[0, +90\text{d}]$). Quantifies trajectory inflections ($\Delta \text{HbA}_{1\text{c}}$, Time-in-Range delta $\Delta\text{TIR}$) strictly as *observed statistical associations*, explicitly documenting confounding factors (diet, illness, adherence lapses).

### Objective 4: Short-Term Risk Escalation from Instability & Adverse Trends (O4)
- **Primary Research Question:** *Can continuous glucose volatility and adverse clinical trajectories predict short-term (60-minute acute hypoglycemia) and medium-term (30-day hospitalization/glycemic deterioration) risks with rigorous calibration and bounded uncertainty?*
- **Scope & Novelty:** Evaluates statistical baselines, Gradient Boosted Decision Trees (CatBoost, LightGBM, XGBoost), and recurrent architectures (LSTM, GRU, GRU-D). Applies split conformal prediction to output valid 90% prediction intervals ($\hat{y} \pm \delta$) with Expected Calibration Error (ECE) $< 0.05$.

### Objective 5: Digital Decision Awareness in Clinician Workflow (O5)
- **Primary Research Question:** *How can multi-source risk scores, longitudinal trends, and feature attributions be synthesized into an interactive workspace that respects clinician cognitive load and preserves human medical authority?*
- **Scope & Novelty:** Architectures an 8-section clinician workspace featuring SHAP-based feature importance, configurable early warning policies, and explicit non-diagnostic statutory disclaimers (`is_diagnostic: false`), ensuring Registered Medical Practitioners retain ultimate authority.

---

## 3. Clinical Intended Use & Regulatory Boundaries

### 3.1 Intended Use Statement
MIND-DM is intended for use by Registered Medical Practitioners (RMPs), endocrinologists, and qualified clinical staff as an adjunct clinical decision-support platform for outpatient adult patients (aged $\ge 18$ years) diagnosed with Type 2 Diabetes Mellitus.

The software aggregates, normalizes, and visualizes longitudinal patient health data, continuous glucose monitoring (CGM) streams, and medication histories. It computes trend indicators, missingness-aware data quality scores, and probabilistic risk estimates to assist clinicians in prioritizing follow-up consultations and identifying patients experiencing glycemic instability.

### 3.2 Non-Diagnostic Regulatory Classification
- **Statutory Safe Harbor:** MIND-DM operates as Non-Device Clinical Decision Support software under **Section 520(o)(1)(E) of the US Federal Food, Drug, and Cosmetic Act** and the **CDSCO Medical Device Rules 2017 (India)**.
- **Explicit Exclusions:**
  1. MIND-DM **does not diagnose** diabetes mellitus or acute clinical emergencies.
  2. MIND-DM **does not autonomously prescribe, titrate, or modify** insulin or oral antihyperglycemic dosages.
  3. MIND-DM **does not function as a closed-loop artificial pancreas controller**.
  4. MIND-DM **must not be used** in acute emergency departments or intensive care units (ICUs) for real-time life-critical alerting.

---

## 4. Cohort Definitions & In-Scope Population

| Dimension | In-Scope Inclusion Criteria | Out-of-Scope Exclusion Criteria |
| :--- | :--- | :--- |
| **Age** | Adults aged $\ge 18$ years at index date | Pediatric populations ($< 18$ years) |
| **Diagnosis** | Confirmed Type 2 Diabetes Mellitus (ICD-10: E11.x) | Type 1 Diabetes Mellitus (E10.x), Gestational Diabetes (O24.4), Pancreatitis-induced diabetes |
| **Setting** | Outpatient diabetes management clinics, telehealth follow-up | Inpatient Intensive Care Units (ICUs), Emergency Resuscitation |
| **Telemetry** | CGM (15-min intervals) or SMBG with $\ge 7$ days longitudinal depth | Single-point screening without longitudinal history |
| **Pharmacotherapy** | Metformin, Sulfonylureas, DPP-4i, SGLT2i, GLP-1 RA, Basal/Bolus Insulin | Experimental unapproved investigational compounds |

---

## 5. Epistemic Transparency & Evidence Hierarchy

To guarantee scientific reproducibility and intellectual integrity, all analytical statements within MIND-DM are explicitly classified according to a 4-tier evidence hierarchy:

$$\text{Confidence Level} = f(\text{Data Completeness}, \text{Source Authority}, \text{Calibration Guarantee})$$

1. **Grade A (Measured Observation):** Direct physiological records from certified sensors or laboratory instruments (e.g., venous $\text{HbA}_{1\text{c}}$ from accredited laboratory).
2. **Grade B (Dispensed/Verified Event):** Confirmed administrative or device records (e.g., pharmacy dispensing claim, smart pill cap timestamp).
3. **Grade C (Calibrated In-Silico Estimate):** Probabilistic risk score with documented 90% conformal coverage and ECE $< 0.05$.
4. **Grade D (Self-Reported / Heuristic Inference):** Patient self-entered logbook entries or rule-based trend extrapolations.

Under this standard, MIND-DM never presents an in-silico model prediction as an established biological fact. Every risk indicator surfaces its underlying features, data quality score, and confidence bounds.
