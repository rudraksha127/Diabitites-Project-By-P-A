# MIND-DM: Experimental Boundaries & Research Track Segregation
## Document ID: `P01_EXPERIMENTAL_BOUNDARIES.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Programme Stage:** Prompt 01 of 54 — Research Scope, Objectives & Experimental Boundaries  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Foundation  
**Companion Documents:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) | [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md) | [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md)

---

## 1. Architectural & Methodological Independence

A core scientific principle of MIND-DM is the **strict architectural segregation** between Track A (Physiological CGM Time-Series Intelligence) and Track B (Longitudinal Electronic Health Record & Medication Intelligence).

```
+----------------------------------------------------------------------------------------------------+
|                                    ARCHITECTURAL SEGREGATION                                       |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|    FEATURE                      TRACK A: CGM TIME-SERIES             TRACK B: LONGITUDINAL EHR     |
|    -----------------------      -------------------------------      --------------------------    |
|    Temporal Resolution:         5 minutes                            Months to Quarters to Years   |
|    Observation Frequency:       Dense (~288 points/day)              Sparse (1 to 4 encounters/yr) |
|    Underlying Biology:          Acute interstitial glucose kinetics  Chronic end-organ pathology   |
|    Input Modality:              Univariate/Multivariate float stream Relational tables, codes, labs|
|    Missingness Mechanism:       Sensor drop, Bluetooth, PISA         Informative visit scheduling  |
|    Primary Target:              Next 30-60 min glucose level / hypo  6-12 mo HbA1c deterioration   |
|    Hardware/EHR Sensitivity:    Sensor manufacturer, enzyme decay    Coding system (ICD/LOINC/Rx)  |
|                                                                                                    |
|    +------------------------------------------------------------------------------------------+    |
|    | SCIENTIFIC BOUNDARY: NO NAIVE CONCATENATION OR SYNTHETIC PATIENT GRAFTING IS PERMITTED.  |    |
|    +------------------------------------------------------------------------------------------+    |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

### 1.1 Why Tracks A and B Cannot Be Merged into a Monolithic Pipeline
1. **Mathematical Incompatibility of Temporal Scales:**
   - Track A operates at a temporal frequency of $f \approx 3.33\text{ mHz}$ (one observation every 300 seconds).
   - Track B operates at an irregular encounter frequency of $f \approx 10^{-7}\text{ Hz}$ (one observation every $10^6$ to $10^7$ seconds).
   - Attempting to force both modalities into a single uniform recurrent cell or attention matrix either requires massive oversampling (millions of empty steps with missing masks for EHR covariates) or destructive downsampling (averaging CGM into quarterly summaries, completely erasing the short-horizon glycemic variability that CGM is collected to observe).
2. **Distinct Clinical and Pathophysiological Questions:**
   - Track A answers: *"Will this patient suffer neuroglycopenia or dangerous hyperglycemia in the next 30 to 60 minutes?"*
   - Track B answers: *"Is this patient's current outpatient pharmacotherapeutic regimen failing, requiring treatment escalation before irreversible microvascular damage occurs over the coming year?"*
3. **Cohort Independence in Available Open Datasets:**
   - None of the publicly available research datasets (e.g., ShanghaiT1DM, ShanghaiT2DM, DiaTrend, Glucose-ML, HUPA-UCM) overlap with the open longitudinal EHR cohorts (MIMIC-IV, UCI 130-US Hospitals, SIDIAP).
   - Any attempt to synthetically concatenate CGM streams from one patient with the EHR laboratory and medication trajectory of an unrelated patient is scientifically invalid, introduces synthetic confounding, and violates basic research integrity principles.

---

## 2. Track A Specification: Physiological CGM Time-Series Intelligence

### 2.1 Research Focus & Signal Characteristics
Track A is dedicated to high-frequency, near-real-time physiological monitoring and short-term trajectory forecasting.

- **Primary Input Modality:** Continuous Glucose Monitoring (CGM) sensor streams sampled every 5 minutes.
- **Signal Physiology:** Electrochemical detection of glucose concentration in interstitial subcutaneous fluid.
- **Physiological Sensor Lag:**
  - Glucose diffuses from intravascular capillaries across the endothelial wall into the interstitial space.
  - This induces a physiological delay of $\tau_{lag} \approx 5\text{ to }15\text{ minutes}$ relative to venous or capillary blood glucose.
  - Models must account for this lag: a sudden drop in interstitial glucose indicates a blood glucose drop that began 10 minutes earlier.
- **Sensor Hardware Discrepancies:**
  - *Dexcom (G4, G5, G6, G7):* Enzymatic glucose oxidase, factory-calibrated or user-calibrated, high sampling stability.
  - *Abbott Freestyle Libre (1, 2, 3):* Flash glucose monitoring (FGM) or continuous stream, wired enzyme technology, factory-calibrated.
  - *Medtronic Guardian:* Often coupled with sensor-augmented pumps, requires capillary blood calibrations.
  - *Rule:* Sensor manufacturer and generation must be tracked as covariate metadata; cross-sensor transferability must be explicitly evaluated for domain shift.

### 2.2 Artefact Taxonomy & Signal Processing Boundaries
Sensor readings must be screened against a formal taxonomy of physical and electrical artefacts:

```
+----------------------------------------------------------------------------------------------------+
|                                    CGM ARTEFACT TAXONOMY                                           |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  1. Pressure-Induced Sensor Attenuation (PISA):                                                    |
|     * Mechanism: Physical compression of tissue during sleep restricts local capillary perfusion.  |
|     * Signature: Precipitous nocturnal drop (>4 mg/dL/min) with immediate sharp rebound upon       |
|       pressure release, without carbohydrate intervention.                                         |
|     * Danger: Triggers false nocturnal hypoglycemia alerts, awakening patient unnecessarily.       |
|                                                                                                    |
|  2. Sensor Warmup Drift:                                                                           |
|     * Mechanism: Electrochemical stabilization during first 2-12 hours post-insertion.              |
|     * Signature: High variance, erratic swings, severe divergence from fingerstick reference.      |
|     * Action: Excluded or flagged with widest uncertainty bounds.                                  |
|                                                                                                    |
|  3. Complete Packet Dropout:                                                                       |
|     * Mechanism: Bluetooth transmission interruption, receiver distance, sensor detachment.        |
|     * Signature: Contiguous NaN values for 15 min to >120 min.                                     |
|     * Action: Imputation allowed up to 30 min; beyond 30 min, invoke Task E abstention.            |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

### 2.3 Mathematical Boundaries for Track A
- Physiological rate of change boundary: $|dG/dt| \le 4.0\text{ mg/dL/min}$. Any reading exceeding this gradient must be flagged for secondary validation before being accepted as physiological truth.
- Absolute physiological bounds: $G(t) \in [20, 600]\text{ mg/dL}$. Values outside this window represent sensor electrical saturation, short circuits, or detachment.

---

## 3. Track B Specification: Longitudinal T2D Intelligence

### 3.1 Research Focus & Clinical Modality
Track B models multi-month and multi-year outpatient clinical trajectories to predict glycemic deterioration and guide proactive pharmacological review.

- **Primary Input Modality:** Structured Electronic Health Records (EHR), outpatient laboratory registries, pharmacy dispensing/prescription logs, and diagnostic coding.
- **Observation Frequency:** Intermittent, sparse encounters occurring every 3 to 12 months.
- **Pathophysiological Focus:**
  - Progressive beta-cell decline in Type 2 Diabetes.
  - Development of insulin resistance, glucotoxicity, and lipotoxicity.
  - Longitudinal trajectory of Glycated Hemoglobin ($\text{HbA}_{1c}$), reflecting chronic glycemic exposure over the erythrocyte lifespan (~120 days).

### 3.2 Inpatient vs. Outpatient Methodological Segregation
> [!CRITICAL]
> **Strict Clinical Setting Segregation:**  
> Inpatient hospital EHR datasets (e.g., MIMIC-IV ICU/ED, UCI 130-US Hospitals) represent acute, high-acuity crisis care (sepsis, surgery, acute myocardial infarction, diabetic ketoacidosis, hyperosmolar hyperglycemic state).  
> Outpatient / Primary Care EHR datasets (e.g., SIDIAP, ambulatory endocrinology clinics) represent chronic, stable disease management.
> - Models trained on inpatient data **CANNOT** be deployed for outpatient glycemic deterioration prediction.
> - Inpatient glucose instability is driven by acute illness, intravenous dextrose, high-dose corticosteroids, surgical stress, and parenteral nutrition.
> - Outpatient deterioration is driven by gradual lifestyle changes, secondary drug failure, and medication non-adherence.
> - Track B maintains distinct validation tracks for outpatient longitudinal deterioration vs. inpatient readmission risk.

### 3.3 Structured Medication Regimen Modeling
Track B explicitly tracks pharmacotherapeutic lines of therapy:
1. **Tier 1 (First-Line Monotherapy):** Metformin (unless contraindicated by eGFR $< 30\text{ mL/min/1.73m}^2$).
2. **Tier 2 (Second-Line Dual Therapy):** Metformin + SGLT2i, GLP-1 RA, DPP-4i, or Sulfonylurea.
3. **Tier 3 (Third-Line Triple Therapy):** Oral combinations + GLP-1 RA.
4. **Tier 4 (Injectable Intensification):** Basal insulin initiation, followed by basal-bolus or premixed insulin regimens.

**The "Prescription $\neq$ Ingestion" Invariant:**
EHR prescription records document physician intent and drug dispensing; they do not prove that the patient ingested the medication according to schedule. Track B models treat medication variables as *intended exposure with adherence uncertainty*, actively incorporating prescription gap analysis (e.g., Proportion of Days Covered [PDC] or Medication Possession Ratio [MPR]) when dispensing data is accessible.

---

## 4. Prohibited Cross-Track Operations & Anti-Patterns

The following operations are formally forbidden across all experimental stages of MIND-DM:

```
[PROHIBITED OPERATIONS]
1. Synthetic Cross-Dataset Patient Stitching:
   Combining CGM stream from Patient X (e.g., ShanghaiT1DM) with EHR history from Patient Y (e.g., SIDIAP).
   --> REASON: Creates physiologically fictitious entities with no clinical or biological validity.

2. Global Time Collapse:
   Downsampling 5-minute CGM into a single 3-month scalar mean to merge directly with HbA1c.
   --> REASON: Erases glycemic variability, MAGE, time in hypoglycemia, and postprandial excursions.

3. Cross-Track Label Inversion:
   Using acute CGM hypoglycemia detection metrics (e.g., Clarke Error Grid) to evaluate multi-year HbA1c progression.
   --> REASON: Methodological category error; confounding diagnostic standards.

4. Naive Inpatient-to-Outpatient Transfer:
   Training a deterioration model on ICU glucose records (MIMIC-IV) and applying it to primary care T2D outpatients.
   --> REASON: Severe confounding by indication, acute stress hyperglycemia, and ICU intravenous interventions.
```

---

## 5. Late-Stage Gated Hierarchical Fusion (Conditions & Prerequisites)

MIND-DM does not rule out future multi-scale integration, but establishes strict prerequisites before any hierarchical fusion can be attempted:

### 5.1 Prerequisites for Hierarchical Integration
A multi-scale model (linking acute CGM dynamics with chronic EHR progression) may **only** be explored if:
1. A single, unified, verifiable patient cohort is identified where identical individual patients have **both** continuous multi-week/month CGM recordings **and** concurrent multi-year outpatient EHR records with validated laboratory outcomes.
2. The model architecture explicitly respects multi-scale time hierarchy (e.g., a two-tier hierarchical Bayes or hierarchical attention network, where the fast-scale CGM representation is summarized into localized distributional embeddings rather than naive point concatenation).
3. The clinical utility of the fused model demonstrates statistically significant incremental value over the independent Track A and Track B models evaluated separately.

*Current Status:* Publicly available open-source datasets do not currently satisfy Condition 1 in sufficient sample size. Therefore, Tracks A and B remain strictly independent until such a cohort is formally verified and ingested under proper data use agreements.
