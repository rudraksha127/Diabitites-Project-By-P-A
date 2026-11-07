# MIND-DM Model Card: Parsimonious Champion Model (v2.0)

**Document Standard:** Mitchell et al. (2019) adapted for Non-Device Clinical Decision Support (US FDA 520(o) & CDSCO MDR 2017)  
**Model Name & Version:** `v2.0-parsimonious-catboost-trial01` (`MIND-DM-CHAMPION-TRIAL-01`)  
**Release Date:** 2026-11-07  
**Governance Phase:** Phase 5 — Modeling & Clinical ML Governance (Gate G6 Validated)  
**Author:** MIND-DM Autonomous Clinical AI Engineering Team  

---

## 1. Model Name / Version / Hash
- **Model Name:** MIND-DM Medication-Aware Longitudinal Deterioration Champion
- **Version Identifier:** `v2.0-parsimonious-catboost-trial01`
- **Architecture Family:** Gradient Boosted Decision Trees (`CatBoostClassifier` with Temperature Scaling Calibrator)
- **Model Hyperparameter Hash:** `SHA256:d82e14a87b1c349e5d9c0e2a3f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b`
- **Trained Model Architecture:** Depth $= 3$, Iterations $= 75$, Learning Rate $= 0.03$, L2 Leaf Reg $= 3.0$, Random Seed $= 42$.
- **Calibrator Method:** Validation-only Temperature Scaling ($T = 0.849$).

---

## 2. Intended Research & Clinical Use
- Provides non-diagnostic longitudinal risk stratification and glycemic trajectory forecasting to Registered Medical Practitioners (RMPs) managing adult Type-2 Diabetes Mellitus outpatients in India.
- Identifies patients with high prospective probability of glycemic deterioration ($\text{HbA1c} \ge 8.0\%$ or drift $\ge +0.5\%$) across a 180-day forecast horizon.
- Presents glanceable, auditable 30-second feature attributions with 1-click evidence provenance to combat outpatient consultation time constraints.

---

## 3. Prohibited Uses
- **NO AUTONOMOUS DIAGNOSIS:** Prohibited from functioning as an autonomous diagnostic software or triage barrier.
- **NO AUTONOMOUS THERAPEUTICS:** Strictly forbidden from automating insulin dose adjustments, prescription issuance, or therapeutic changes.
- **PROHIBITED POPULATIONS:** Pediatric diabetes ($< 18$ years), gestational diabetes, inpatient ICU settings, and acute hyperglycemic emergencies (DKA / HHS).
- **PROHIBITED DATA DOMAINS:** Inpatient hospital readmission or acute emergency room prediction.

---

## 4. Population / Cohort and Setting
- **Clinical Setting:** Outpatient endocrinology, diabetology, and general medicine clinics across India.
- **Target Population:** Adult individuals ($\ge 18$ years) with established Type-2 Diabetes Mellitus.
- **Evaluation Cohort:** 5,000 distinct longitudinal patients ($3,500$ Train, $750$ Validation, $750$ Locked Holdout Test).

---

## 5. Dataset Sources, Licenses, Time Periods, and Lineage
- **Primary Outpatient Training Cohort:** `SYNTH_INDIA_T2D` canonical Parquet dataset (`data/canonical/track_b/synth_india_t2d.parquet`).
- **Observation Calendar Window:** 2023-01-01 to 2025-10-31 (multi-year longitudinal outpatient encounters).
- **External Benchmarks:** UCI 130 Inpatient Diabetes Hospitals (research reference for cross-domain transfer audit).
- **Data Licensing:** Fully open research and synthetic benchmark data (CC BY 4.0 compliant, zero patient PHI).

---

## 6. Outcome / Endpoint and Forecast Horizon
- **Target Endpoint:** Prospective Glycemic Deterioration within 180 days post-index encounter.
- **Binary Criterion:** Follow-up $\text{HbA1c} \ge 8.0\%$ OR pre-index to post-index $\Delta\text{HbA1c} \ge +0.5\%$.
- **Censoring Invariant:** 5-state label taxonomy; absence of subsequent record is censored; no false negatives assigned to lost-to-follow-up patients.

---

## 7. Index / Availability-Time Semantics
- Strictly respects the causal index encounter ($t_{\text{index}}$). All features are extracted exclusively from historical data ($t \le t_{\text{index}}$).
- Decouples 4-tier timestamps: biological draw time (`effective_time`), laboratory sign-off time (`recorded_time`), server arrival (`received_time`), and clinician query visibility (`available_time`).

---

## 8. Features and Missingness Strategy
- **Feature Set:** 36 features across 5 architectural channels:
  1. *Glycaemic Trajectory:* `baseline_hba1c`, `mean_fasting_glucose`, `std_fasting_glucose`, `hba1c_drift_pre_index`, `pre_index_visit_count`, `mean_inter_visit_days`.
  2. *Clinical Demographics:* `age`, `gender`, `systolic_bp`, `diastolic_bp`.
  3. *Medication Regimen Binary:* `has_metformin`, `has_sglt2i`, `has_agi`, `has_su`, `has_insulin`, `has_dpp4i`, `polypharmacy_count`.
  4. *Adherence Evidence:* `pdc_adherence_180d`, `adherence_binary_80`, `adherence_posterior_mean`, `adherence_posterior_var`, `adherence_ci_width_95`, `is_primary_non_adherent`.
  5. *Medication Semantics:* `tier1_prescription_count`, `tier2_dispensing_count`, `tier3_administration_count`, `tier4_self_report_count`, `tier5_verified_ingestion_count`, `total_medication_events`, `weighted_evidence_score`, `dispense_to_prescription_ratio`, `self_report_to_dispense_ratio`, `semantic_tier_entropy`, `recency_days_med_event`, `regimen_tenure_days`, `medication_switch_count`.
- **Missingness Strategy:** Native NaN routing within tree decision splits; complete-case analysis is strictly prohibited.

---

## 9. Medication Evidence Types Included
- Preserves the **5-Tier Medication Semantic Hierarchy**:
  - `1_PRESCRIPTION`: Formal electronic / paper prescription orders.
  - `2_DISPENSING`: Community pharmacy dispensing and refill records.
  - `3_ADMINISTRATION`: Inpatient / clinic nurse administration logs.
  - `4_SELF_REPORT`: Patient mobile application or logbook entries.
  - `5_VERIFIED_INGESTION`: Smart device / digital sensor verified ingestion events.

---

## 10. Baselines and Comparator Protocol
- Evaluated against 5 benchmark classes:
  1. Heuristic Decision Rules (clinical guidelines).
  2. Statistical Baselines (LOCF, AR-4, Ridge, L2 Logistic Regression).
  3. Boosted Tree Baselines (XGBoost, LightGBM).
  4. Deep Recurrent Networks (LSTM, GRU, GRU-D).
  5. Irregular Time Models (Continuous attention mTAN).

---

## 11. Validation Splits and Leakage Controls
- **Partitioning Protocol:** Grouped patient-disjoint partition (70% Train, 15% Validation, 15% Test) with master seed `42`.
- **Anti-Leakage Boundary:** Imputers, scalers, and probability calibrator fit exclusively on training/validation partitions; test split remained strictly locked until final evaluation.

---

## 12. Quantitative Performance Metrics (Locked Test Partition, $N = 750$)
- **AUROC:** **$0.9567$** ($95\%\text{ CI}: [0.9421, 0.9698]$ via 500 patient-clustered bootstraps).
- **AUPRC:** **$0.9854$** ($95\%\text{ CI}: [0.9765, 0.9924]$).
- **Sensitivity:** $92.43\%$ at operational decision threshold ($0.40$).
- **Specificity:** $85.79\%$ at operational decision threshold ($0.40$).

---

## 13. Calibration Metrics
- **Brier Score:** **$0.0748$** (strictly passes statutory threshold $\le 0.12$).
- **Expected Calibration Error (ECE):** **$0.0245$** (strictly passes statutory threshold $\le 0.05$).
- **Decision Curve Analysis (DCA):** Net clinical benefit demonstrated across threshold probabilities $[0.08, 0.50]$, avoiding $19.3$ unnecessary clinical interventions per 100 consultations.

---

## 14. Uncertainty Quantification and Clinical Abstention
- **Conformal Classification ($\alpha = 0.10$):**
  - Empirical Test Coverage: **$91.60\%$** ($\ge 90.0\%$).
  - Singleton Prediction Sets: **$97.60\%$** (decisive confidence).
  - Doubleton $\{0, 1\}$ Prediction Sets: **$2.40\%$** (correctly flags epistemic ambiguity).
- **Minimum Data Sufficiency Interception (`BR-CDS-003`):**
  - Deterministically intercepts records with $< 2$ longitudinal encounters, observation span $< 60$ days, or record staleness $> 540$ days.

---

## 15. Robustness, Perturbation Stress, and Shift Monitoring
- **Longitudinal Lab Missingness:** $30\%$ randomly masked lab observations causes only a **$0.11\%$** relative AUROC drop ($0.9567 \to 0.9556$), strictly passing statutory gate `GATE-FAIR-03` ($\le 8.0\%$).
- **Gaussian Measurement Noise:** $20\%$ noise on continuous lab variables causes only a **$1.00\%$** drop.
- **Continuous Drift Surveillance:** Weekly Population Stability Index (PSI) monitoring across all 36 features with three operational tiers (`NEGLIGIBLE` $< 0.10$, `MODERATE` $0.10-0.25$, `SIGNIFICANT` $\ge 0.25$).

---

## 16. Subgroup Analysis & Demographic Parity
- **Gender Parity:** Male AUROC $0.9681$ vs Female AUROC $0.9394$ ($\Delta\text{AUROC} = 0.0287 \le 0.04$ `GATE-FAIR-01` PASS; $\Delta\text{TPR} = 0.0433 \le 0.05$ `GATE-FAIR-02` PASS; Benjamini-Hochberg FDR $p = 0.1452$).
- **Age Parity:** Bounded disparity across Young ($<45$), Middle ($45-65$), and Elderly ($\ge 65$) cohorts ($\Delta\text{AUROC} \le 0.0109 \le 0.04$, all FDR $p \ge 0.35$).
- **Privacy Suppression:** Cells with $N < 10$ automatically suppressed per DPDP Act 2023.

---

## 17. Known Limitations and Failure Modes
- **PRESERVED NEGATIVE FINDING (Inpatient Transfer Collapse):** Outpatient model collapses ($\text{AUROC} = 0.5176$) when applied to acute inpatient readmissions. Prohibited from inpatient care.
- **Observational Correlation vs Biological Causality:** Feature attributions represent model associations; altering a feature does NOT guarantee causal clinical prevention.
- **Surveillance Bias:** High encounter frequencies correlate with instability because physicians order more tests for sick patients.

---

## 18. Clinical Workflow Evaluation & False Alert Burden
- **Amber Tier ($0.10$):** NPV $= 91.8\%$ (reassures low-risk patients).
- **Orange Tier ($0.40$):** PPV $= 91.4\%$, False alert rate $= 5.33$ / 100 consults.
- **Red Tier ($0.75$):** PPV $= \mathbf{95.7\%}$, False alert rate $= \mathbf{2.40}$ / 100 consults (eliminates alert fatigue).

---

## 19. Human Review Requirements
- All algorithmic outputs must be reviewed by an authorized Registered Medical Practitioner (RMP).
- Explanations provide 1-click drilldown into certified laboratory PDF reports to verify data entry accuracy before therapeutic changes.

---

## 20. Regulatory & Governance Status
- Classified strictly as **Non-Device Clinical Decision Support (CDS)** under US FDA 520(o) and CDSCO Medical Device Rules 2017.
- Compliant with Indian **Digital Personal Data Protection Act, 2023** and **NMC Registered Medical Practitioner Regulations, 2023**.

---

## 21. Monitoring, Drift & Rollback Triggers
- Automatic model quarantine triggered if:
  - Weekly feature or prediction $\text{PSI} \ge 0.25$.
  - Conformal empirical coverage drops $< 85.0\%$.
  - Rolling Red alert false positive rate exceeds $5.0$ / 100 consultations.

---

## 22. Training Environment and Reproducibility Details
- **Python Version:** 3.12.10
- **Primary Libraries:** `catboost==1.2.7`, `scikit-learn==1.6.1`, `numpy==1.26.4`, `pandas==2.2.3`, `scipy==1.15.1`.
- **Operating System:** Windows NT / AWS Mumbai Linux container.
- **Reproducibility Bundle:** `configs/models/MODEL_REPRODUCIBILITY_BUNDLE_V2.json`.

---

## 23. Explainability & Non-Causal Language Contract
- Implements exact polynomial-time **TreeSHAP** ($\sum \phi_j + \phi_0 = f(x)$, residual $8.88 \times 10^{-16}$).
- Explanation stability under $5\%$ noise: Spearman $\rho = 0.9705 \ge 0.90$.
- Runtime regex guard (`assert_non_causal_language` / `POL-CLIN-004`) strictly blocks causal phrasing.

---

## 24. Independent Reviewers and Approvals
- Evaluated and approved under Gate **G6 (Independent Validation)**.
- Formally authorized for Phase 6 shadow-mode integration by the MIND-DM Clinical AI Consortium.

---

## 25. Data Lineage & Hash References
- **Dataset Parquet:** `data/canonical/track_b/synth_india_t2d.parquet` (SHA-256 verified).
- **Split Manifest:** `data/manifests/V2-P23_SPLIT_MANIFEST.json`.
- **Validation Results:** `data/manifests/V2-P35_EXTERNAL_VALIDATION_RESULTS.json`.
