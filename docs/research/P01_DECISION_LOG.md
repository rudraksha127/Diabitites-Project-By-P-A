# MIND-DM: Scientific & Architectural Decision Log
## Document ID: `P01_DECISION_LOG.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Programme Stage:** Prompt 01 of 54 — Research Scope, Objectives & Experimental Boundaries  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Foundation  
**Companion Documents:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md)

---

## 1. Scientific Decision Records (SDR)

```
+----------------------------------------------------------------------------------------------------+
|                                    DECISION LOG INDEX                                              |
+----------------------------------------------------------------------------------------------------+
| SDR-001: Strict Two-Track Segregation (Fast CGM vs Slow EHR)                       --> APPROVED    |
| SDR-002: Rejection of Universal 98% Target; Adoption of Error Grids & Calibration   --> APPROVED    |
| SDR-003: CDSS Non-Autonomous & Non-Prescriptive Boundary (SaMD Class II Readiness)  --> APPROVED    |
| SDR-004: Prescription != Ingestion Principle in Medication-Aware Modeling           --> APPROVED    |
| SDR-005: Extreme Reading Management & Multi-Stage Artefact Filtering                --> APPROVED    |
| SDR-006: Patient-Level Zero-Leakage Chronological Validation Protocol                --> APPROVED    |
| SDR-007: Conformal Prediction & Selective Metacognitive Abstention                  --> APPROVED    |
| SDR-008: Standardized Unit & Ontology Harmonization Governance                      --> APPROVED    |
+----------------------------------------------------------------------------------------------------+
```

---

### SDR-001: Strict Two-Track Segregation (Fast CGM vs Slow EHR)
- **Status:** APPROVED
- **Context:** Diabetes involves fast interstitial glucose kinetics (5-minute intervals) and slow chronic microvascular/macrovascular disease progression (months to years). Open datasets cover either dense CGM (ShanghaiT1DM/T2DM, DiaTrend) or longitudinal EHR (SIDIAP, MIMIC-IV, UCI 130), with distinct patient cohorts.
- **Decision:** Establish two completely independent research tracks: **Track A** (CGM Time-Series Intelligence) and **Track B** (Longitudinal T2D Intelligence). Prohibit naive cross-modality pooling or synthetic patient-level data stitching.
- **Rationale:** Prevents severe temporal mismatch, artificial missingness inflation, and clinically ungrounded synthetic feature pairing.
- **Alternatives Considered:**
  1. *Unified Multi-Scale Monolith:* Single neural architecture ingesting both modalities with extensive forward-fill/zero-padding. *Rejected:* Induces severe confounding, massive memory inefficiency, and ungrounded data generation.
  2. *CGM Downsampling to Quarterly Summaries:* Average CGM into 3-month metrics to match EHR. *Rejected:* Erases glycemic variability, postprandial spikes, and acute hypoglycemic episodes.
- **Consequences:** Track A and Track B maintain dedicated pipelines, distinct tasks, separate baselines, and independent metrics.

---

### SDR-002: Explicit Rejection of Universal 98% Accuracy Target
- **Status:** APPROVED
- **Context:** In healthcare machine learning, naive claims of $\ge 98\%$ accuracy across complex predictive tasks are scientifically ungrounded, clinically meaningless, and typically indicate severe class imbalance exploitation, data leakage, or synthetic over-simplification.
- **Decision:** Explicitly reject a universal 98% accuracy benchmark. Adopt clinically grounded, task-specific evaluation suites:
  - *Regression (Task A):* Clarke Error Grid Analysis (CEGA) Zone A $\ge 80\%$, Zone A+B $\ge 98\%$, Parkes Error Grid Analysis (PEGA), MAE, and RMSE.
  - *Classification (Tasks B & C):* Area Under the Precision-Recall Curve (AUPRC), Area Under the ROC (AUROC), sensitivity at fixed high specificity, Brier score, and Expected Calibration Error (ECE).
- **Rationale:** Clinical decision safety depends on *where* errors occur. An error in CEGA Zone A/B is clinically benign, whereas an error in Zone D/E (e.g., predicting hyperglycemia when the patient is actually in severe hypoglycemia) can be fatal.
- **Consequences:** All evaluation protocols in Prompts 09–14 must evaluate zone-wise clinical risk rather than raw accuracy.

---

### SDR-003: Non-Autonomous & Non-Prescriptive Clinical Decision Support (CDSS)
- **Status:** APPROVED
- **Context:** Regulatory frameworks (US FDA, EU MDR 2017/745) classify autonomous prescribing and artificial pancreas algorithms as high-risk devices (Class III).
- **Decision:** Bound MIND-DM strictly as a **Clinical Decision Support System (CDSS)**. The system provides calibrated forecasts, risk trajectories, uncertainty bounds, and explainable alerts to clinicians and patients. It shall **never** generate autonomous medication prescription orders, dose titrations, or automated insulin infusion commands.
- **Rationale:** Maintains human-in-the-loop clinical oversight, minimizes patient safety risks, and aligns with SaMD Class IIa/IIb development standards.
- **Consequences:** All UI prototypes, warning engines, and risk escalators must require licensed human review and confirmation before taking clinical action.

---

### SDR-004: Medication-Awareness Modeling Principle: Prescription $\neq$ Ingestion
- **Status:** APPROVED
- **Context:** In longitudinal observational EHR and registry data, the presence of an active medication order or pharmacy dispensation does not guarantee that the patient ingested the medication as prescribed.
- **Decision:** In Track B modeling, medication history shall be represented as *intended pharmacotherapy exposure with adherence uncertainty*. Where available, calculate objective adherence proxies (Proportion of Days Covered [PDC] or Medication Possession Ratio [MPR]).
- **Rationale:** Assuming 100% adherence induces severe label noise, distorts drug efficacy estimates, and misclassifies behavioral non-adherence as pharmacological drug failure.
- **Consequences:** Models must incorporate medication regimen transitions, class additions, and dosage adjustments while explicitly noting that unmeasured non-adherence remains a key unmeasured confounder.

---

### SDR-005: Extreme Glucose Reading Management & Multi-Stage Artefact Filtering
- **Status:** APPROVED
- **Context:** CGM sensors occasionally record extreme values ($<40\text{ mg/dL}$ or $>400\text{ mg/dL}$). Deleting all extreme values destroys genuine severe hypoglycemic/hyperglycemic events, while keeping all extreme values introduces sensor noise and compression artefacts into model training.
- **Decision:** Implement a three-tier algorithmic triage for extreme values:
  1. *Physical Plausibility Bounds:* Readings $G(t) < 20\text{ mg/dL}$ or $> 600\text{ mg/dL}$ are classified as sensor electrical failure / detachment and masked as missing.
  2. *Kinetic Consistency Check:* Rate-of-change $|dG/dt| > 4.0\text{ mg/dL/min}$ triggers the artefact filter (wavelet / curvature test) to discriminate PISA compression from true physiology.
  3. *Clinical Preservation:* Confirmed rapid drops accompanied by plausible temporal recovery or clinical event markers are preserved and highlighted as critical training examples.
- **Rationale:** Preserves clinical sensitivity to acute life-threatening episodes while filtering unphysiological sensor noise.

---

### SDR-006: Patient-Level Zero-Leakage Chronological Validation Protocol
- **Status:** APPROVED
- **Context:** Random train-test splitting across time-series or multi-encounter EHR records causes catastrophic data leakage (the model memorizes patient-specific baseline glucose or physiology, artificially inflating performance).
- **Decision:** Mandatory enforcement of **Patient-Level Grouped Chronological Splitting**:
  1. All records for any individual patient belong exclusively to either Train, Validation, or Test.
  2. Within each patient trajectory, training windows must precede evaluation windows chronologically.
  3. Preprocessing statistics (mean, variance, min-max scalers, imputation medians) must be computed strictly on the training partition and applied out-of-sample to validation and test partitions.
- **Rationale:** Eliminates data leakage, ensuring that reported performance accurately reflects generalization to unseen patients in clinical practice.

---

### SDR-007: Calibrated Uncertainty Quantification & Metacognitive Selective Prediction
- **Status:** APPROVED
- **Context:** Overconfident neural network predictions under distribution shift (e.g., sensor detachment, patient illness, novel medication) can mislead clinicians and cause patient harm.
- **Decision:** Integrate formal uncertainty quantification (Conformal Prediction, Deep Evidential Learning, or Monte Carlo Dropout) and establish **Task E (Metacognitive Data-Quality & Uncertainty Gate)**. The model is endowed with the capacity for *selective prediction* (abstention/rejection): when predictive uncertainty exceeds calibrated safety thresholds, the system suppresses raw numerical output and issues an "Uncertain / Data Incomplete — Perform Clinical Fingerstick" warning.
- **Rationale:** In clinical medicine, a safe non-prediction is vastly superior to a confidently incorrect prediction.

---

### SDR-008: Standardized Unit & Ontology Harmonization Governance
- **Status:** APPROVED
- **Context:** CGM and EHR datasets utilize divergent measurement units ($\text{mg/dL}$ vs. $\text{mmol/L}$; DCCT $\%$ vs. IFCC $\text{mmol/mol}$) and diverse coding ontologies (ICD-9 vs ICD-10, NDC vs ATC vs RxNorm).
- **Decision:** All ingested data must pass through a strict harmonization layer before entering any feature engineering or modeling pipeline:
  - Glucose: Standardized to $\text{mg/dL}$ ($1\text{ mmol/L} = 18.0182\text{ mg/dL}$).
  - $\text{HbA}_{1c}$: Dual-standardized to $\%$ and $\text{mmol/mol}$.
  - Medications: Mapped to WHO ATC classification.
  - Labs: Mapped to LOINC codes.
- **Rationale:** Prevents unit mismatch catastrophes and ensures reproducibility across multi-center datasets.

---

## 2. Unresolved Scientific Questions & Open Research Issues Ledger

The following open questions are formally documented, categorized, and assigned to subsequent stages of the 54-prompt programme:

| Issue ID | Domain | Unresolved Question / Research Challenge | Dependencies / Target Stage | Mitigation / Interim Plan |
| :--- | :--- | :--- | :--- | :--- |
| **OQ-001** | Clinical / Track B | Optimal clinical threshold for outpatient $\text{HbA}_{1c}$ deterioration ($\Delta \ge 0.5\%$ vs. $\Delta \ge 1.0\%$ vs. threshold crossing $>8.0\%$). | Requires formal sign-off from Clinical Advisory Panel (Prompts 02–04). | Dual-report both continuous delta ($\ge 0.5\%$) and categorical failure ($>8.0\%$). |
| **OQ-002** | Track A / Hardware | Heterogeneity in sensor lag across manufacturers (Dexcom G6 enzymatic vs. FreeStyle Libre 2 wired enzyme). | Empirical lag analysis in Prompt 03 & 04. | Model sensor manufacturer as an explicit categorical covariate; evaluate cross-device transfer. |
| **OQ-003** | Track B / Governance | Data Use Agreement (DUA) and institutional review requirements for external primary care registries (SIDIAP). | Regulatory & data governance workflows (Prompts 02–03). | Use open-access benchmarks (UCI 130-US Hospitals, synthetic MIMIC-IV demo) for initial pipeline prototyping. |
| **OQ-004** | Track A / Clinical | Accurate automated discrimination between nocturnal hypoglycemia vs. sleeping on the sensor (PISA). | Wavelet & curvature filter evaluation in Prompts 03–06. | Incorporate accelerometer / wristband telemetry where available (DiaTrend); apply rate-of-change gating. |
| **OQ-005** | Human Factors | Target alert frequency ceiling to prevent clinical alert fatigue without missing true nocturnal hypoglycemic nadirs. | Clinical advisory review & simulation experiments in Prompts 11–13. | Implement tiered escalation and user-configurable alert quiet hours for non-critical warnings. |
| **OQ-006** | Track B / Causal | Distinguishing drug failure from non-adherence in observational EHR when dispensing records are sparse. | Target trial emulation and sensitivity analysis (Prompts 05–08). | Treat medication variables strictly as intended therapy; report sensitivity bounds under unmeasured non-adherence. |
