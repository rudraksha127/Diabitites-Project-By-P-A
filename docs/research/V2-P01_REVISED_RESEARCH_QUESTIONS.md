# V2-P01: Revised Research Questions & Hypotheses
## MIND-DM: Medication-Aware Longitudinal Diabetes Management System
**Date:** 2026-11-06
**Source:** `V2-P01_NOVELTY_REGISTER.md`, `V2-P01_CLOSEST_MODEL_COMPARISON.md`, `V2-P01_EVIDENCE_LIMITATIONS.md`
**Status:** Revised based on prior art evidence -- replaces P01_RESEARCH_QUESTIONS.md where indicated

---

## 1. Revision Principles

Per V2-P01 protocol: revise research questions where evidence confirms, refines, or contradicts original hypotheses. Do not claim novelty where prior art exists. Mark confidence in each hypothesis.

| Revision Type | Symbol | Meaning |
|---------------|--------|---------|
| Confirmed | + | Prior art supports hypothesis; MIND-DM extends/integrates |
| Refined | ~ | Hypothesis narrowed/scoped based on evidence |
| Contradicted | - | Prior art shows hypothesis unlikely; revise or drop |
| Gated | # | Depends on unresolved blocker (data, access) |
| New | + | Gap identified in prior art; new hypothesis |

---

## 2. Revised Research Questions

### RQ1: Representation of Missing & Irregular Clinical Observations
**Original (P01):** How can missing and irregular clinical observations be represented without losing critical temporal signals?

| Sub-Hypothesis | Original | Revision | Evidence Basis |
|----------------|----------|----------|----------------|
| H1.1_A (Track A): Continuous-time models (GRU-D, Neural ODE, CT-RNN) outperform naive imputation for gaps >15 min | H1.1_A | ~ Refined: GRU-D has only diabetes application (Georga 2022, n=12); Neural CDE/MTAN untested in diabetes. MIND-DM will benchmark GRU-D, Time2Vec, Neural CDE, MTAN on Shanghai + synthetic gaps | Georga 2022 (C); Kidger 2020 (A, non-diabetes); Li 2023 (B, Time2Vec) |
| H1.2_A: Binary missingness mask + dt decay prevents dG/dt distortions | H1.2_A | + Confirmed: Standard practice; MIND-DM enforces as baseline | Che 2018 (GRU-D); Cao 2018 (BRITS) |
| H1.1_B (Track B): Encounter intensity (dt_visit, contact count) predicts metabolic instability | H1.1_B | + Confirmed: Not explicitly tested but biologically plausible; MIND-DM will test | No direct prior art; visit intensity used in DARE as feature |

**Revised RQ1:** How do continuous-time native architectures (GRU-D, Neural CDE, Time2Vec, MTAN) compare against imputation-then-forecast pipelines for CGM forecasting under realistic missingness (sensor dropout, PISA, Bluetooth gaps), and does encounter-intensity encoding improve outpatient T2D deterioration prediction?

---

### RQ2: Discrimination of Noise & Sensor Artefacts from Clinical Events
**Original (P01):** How can measurement noise and sensor artefacts be distinguished from genuine clinically important readings?

| Sub-Hypothesis | Original | Revision | Evidence Basis |
|----------------|----------|----------|----------------|
| H2.1_A: Physiologically constrained multi-scale filter (|dG/dt| > 4, curvature, wavelet) classifies PISA vs true hypo with AUPRC >0.85 | H2.1_A | ~ Refined: Plis 2022 achieved F1 0.84 (TCN+SHAP) on DiaTrend; Dassau 2020 AUC 0.91 (Kalman). MIND-DM target: AUPRC >=0.85 on multi-sensor (Libre + Dexcom) with uncertainty gating | Plis 2022 (B); Dassau 2020 (C) |
| H2.2_A: Uncurated streams inflate false-positive hypo alerts >=30% | H2.2_A | + Confirmed: Plis 2022 shows artefact-induced false alerts; MIND-DM quantifies via Tier 3 gate | Plis 2022 |

**Revised RQ2:** Can a unified PISA detection module (generalizing across Libre/Dexcom) integrated with conformal uncertainty gating reduce false hypoglycemia alerts by >=35% while maintaining >=20 min lead time, compared to uncurated baselines?

---

### RQ3: Model Performance under Data-Quality Heterogeneity
**Original (P01):** Which baseline statistical and ML approaches perform reliably under varying data-quality tiers?

| Sub-Hypothesis | Original | Revision | Evidence Basis |
|----------------|----------|----------|----------------|
| H3.1_A: Deep architectures outperform on clean CGM; gradient boosting more robust at >20% missingness | H3.1_A | + Confirmed: Oviedo 2024 (XGBoost robust to 20% dropout); Contreras 2023 (ensembles best clean). MIND-DM will benchmark across 4 quality tiers (clean, 10%, 20%, 30% synthetic dropout + PISA + noise) | Oviedo 2024 (A); Contreras 2023 (A) |
| H3.1_B: In sparse EHR, regularized linear + boosting competitive with deep unless pre-trained on >=50K trajectories | H3.1_B | + Confirmed: DARE (XGBoost, 14.7K) AUROC 0.82; MedTimeline (Transformer, 48K) AUROC 0.84 (+0.02). MIND-DM will test if India cohort n<10K favors trees | DARE (A); MedTimeline (A) |

**Revised RQ3:** Across 4 data-quality tiers (clean, missingness, noise, PISA, sensor shift), which model families (trees, recurrent, continuous-time, transformer, ensembles) achieve best clinical safety (Clarke A+B) and calibration (ECE), and does pre-training on multi-center CGM (n>10K) unlock deep architecture advantage for Track B?

---

### RQ4: Incremental Value of Time- and Missingness-Aware Architectures
**Original (P01):** Do missingness-aware and time-aware representations improve future glucose prediction compared to standard imputation followed by standard forecasting models?

| Sub-Hypothesis | Original | Revision | Evidence Basis |
|----------------|----------|----------|----------------|
| H4.1_A: Native irregular-time architectures (CT-RNN, Time2Vec, MTAN) achieve statistically significant RMSE reduction vs impute-then-forecast (p<0.01) | H4.1_A | ~ Refined: Georga 2022 (GRU-D) shows promise but n=12; Li 2023 (Time2Vec) shows improvement on regular grid. MIND-DM will test on Shanghai T1DM/T2DM with patient-level CV, Wilcoxon signed-rank | Georga 2022 (C); Li 2023 (B) |

**Revised RQ4:** On Shanghai T1DM/T2DM with patient-level chronological CV, do GRU-D, Time2Vec, Neural CDE, and MTAN achieve statistically significant (p<0.01, Wilcoxon) MAE reduction at 30/60 min horizons vs. best imputation-then-forecast baseline (XGBoost + forward-fill), and does advantage persist under PISA corruption?

---

### RQ5: Incremental Predictive Value of Medication History in T2D
**Original (P01):** Does structured longitudinal medication history provide incremental predictive value for future glycemic deterioration in T2D over laboratory history alone?

| Sub-Hypothesis | Original | Revision | Evidence Basis |
|----------------|----------|----------|----------------|
| H5.1_B: Structured medication vectors (classes, combos, dosage, switching) yield dAUROC >=0.04 over labs alone (p<0.001) | H5.1_B | + Confirmed: DARE +0.03 (near); MedTimeline +0.05. MIND-DM target: dAUROC >=0.04 with adherence uncertainty features (PDC/MPR) | DARE (A); MedTimeline (A) |
| H5.2_B: Distinguishing prescription vs adherence proxies mitigates confounding by treatment change | H5.2_B | + New: No prior art implements this. MIND-DM will model medication evidence types (order, dispense, administer, report, ingest) with probabilistic adherence uncertainty (Beta-Binomial PDC) | SDR-004; Egede 2021 (38% discordance); Vaz 2022 (PDC->HbA1c) |

**Revised RQ5:** Does adding (a) structured medication regimen dynamics + (b) adherence uncertainty (PDC/MPR as Beta-distributed features) + (c) prescription!=ingestion semantic typing yield dAUROC >=0.04 over laboratory-only baseline for 6/12-month T2D deterioration, and does this replicate across UK (CPRD), Spain (SIDIAP), and India cohorts?

---

### RQ6: Model Uncertainty Estimation & Calibration under Distribution Shift
**Original (P01):** How can model uncertainty and calibration be reliably evaluated and maintained under clinical distribution shift?

| Sub-Hypothesis | Original | Revision | Evidence Basis |
|----------------|----------|----------|----------------|
| H6.1_A/B: Split conformal + deep evidential regression achieve 90% PI coverage +/-1.5% in-distribution; coverage drops under shift unless adaptive recalibration | H6.1_A/B | + Confirmed: Contreras 2023 (89.7% coverage, ECE 0.032); Liu 2024 (adaptive conformal 90.2% under shift). MIND-DM will implement both + Tier 1/2/3 gate | Contreras 2023 (A); Liu 2024 (B); Jovanovic 2022 (C) |
| H6.2_A/B: Epistemic uncertainty (MC Dropout, Deep Ensembles, Evidential) enables selective prediction (abstention AUROC >0.85) | H6.2_A/B | ~ Refined: Jovanovic 2022 shows abstention AUROC 0.87 (evidential, n=12). MIND-DM will benchmark ensembles vs evidential vs MC Dropout on multi-sensor shift | Jovanovic 2022 (C); Contreras 2023 (ensembles, A) |

**Revised RQ6:** Can a unified uncertainty framework (split conformal PI + evidential DL + deep ensembles) achieve: (a) ECE <=0.05, (b) 90% PI coverage >=90% in-distribution, (c) >=90% coverage under sensor shift via adaptive conformal, (d) selective prediction abstention AUROC >=0.85 for Tier 3 gating, across Track A and Track B?

---

### RQ7: Conversion to Actionable, Timestamped Early Warnings
**Original (P01):** How can continuous predictions be converted into actionable early-warning indicators minimizing false-alert burden while ensuring clinical lead time?

| Sub-Hypothesis | Original | Revision | Evidence Basis |
|----------------|----------|----------|----------------|
| H7.1_A: Alert mechanism with predicted glucose + dG/dt + uncertainty achieves >=20 min lead time, <=2.0 alerts/day | H7.1_A | + Confirmed: Shin 2022 (22 min, gradient boosting); Wang 2023 (28 min, 1.8/day, GRU). MIND-DM adds uncertainty gating + PISA suppression | Shin 2022 (A); Wang 2023 (B) |
| H7.1_B: Tiered warning (Green/Amber/Red) calibrated to workload identifies >=80% deteriorating patients 3-6 mo prior | H7.1_B | ~ Refined: No prior art for Track B tiered warnings. MIND-DM will design tier thresholds via decision curve analysis on deterioration risk scores | No direct prior art |

**Revised RQ7:** For Track A: Does uncertainty-gated alerting (suppress when Tier 3) + PISA detection reduce alert density to <=2.0/day while maintaining >=20 min lead time for hypo/hyper events? For Track B: Can a Green/Amber/Red tiered system on calibrated deterioration risk achieve >=80% sensitivity at 3-6 months with decision curve net benefit > treat-all/treat-none?

---

## 3. New Research Questions (From Evidence Gaps)

### RQ8: Medication Adherence Uncertainty Quantification (New)
How can Proportion of Days Covered (PDC) and Medication Possession Ratio (MPR) be represented as probabilistic uncertainty features (Beta-Binomial posterior) in T2D deterioration models, and does this improve calibration and net benefit compared to binary medication flags?
- Basis: N-B1 (HIGH novelty); Sokol/Ho/Vaz validate PDC/MPR; zero ML integration
- Target: dECE >=0.02 improvement; dNet Benefit >0 at clinical thresholds

### RQ9: Prescription != Ingestion Semantic Fidelity (New)
What is the optimal probabilistic graphical model for linking medication evidence types (order->dispense->administer->report->ingest) with sensitivity bounds for unmeasured non-adherence, and does this reduce confounding by indication in deterioration risk estimates?
- Basis: N-B2 (HIGH novelty); SDR-004 principle; Egede 38% discordance
- Target: Sensitivity analysis showing risk estimate stability under +/-20% non-adherence

### RQ10: Multi-Site Transportability of Deterioration Models (New)
Can a T2D deterioration model trained on one primary care system (UK CPRD / Spain SIDIAP / India) transport to another with conformal recalibration, and what is the minimum target-site sample size for valid coverage?
- Basis: N-B5 (MEDIUM); DARE (CPRD), Chen (SIDIAP), MedTimeline (US) -- no cross-validation
- Target: Adaptive conformal coverage >=90% with n_calibration >=200 per site

### RQ11: Unified Missingness Taxonomy Validation (New)
Does a unified 4-way missingness taxonomy (sensor dropout, padding, censoring, informative gap) with mechanism-labeling improve downstream task performance vs. track-specific representations, and can sensitivity scenarios (per blueprint Rule 4) bound MNAR bias?
- Basis: N-X1 (MEDIUM); P01 blueprint requires separation of observed missingness from simulated sensitivity
- Target: Ablation showing >=2% MAE/AUROC improvement; sensitivity bounds reported

### RQ12: India-First Cohort Feasibility & Representativeness (Gated)
What is the minimum viable India outpatient T2D cohort (N, follow-up, CGM penetration, dispensing capture) for deterioration modeling, and how does its glycemic/medication profile differ from CPRD/SIDIAP?
- Basis: N-B4 (MEDIUM, BLOCKED D-016); no India cohort exists
- Target: Feasibility report by V2-P21; if unmet, Track B scope revision

---

## 4. Hypothesis Confidence Summary

| RQ | Hypothesis | Confidence | Status |
|----|------------|------------|--------|
| RQ1 | H1.1_A (CT models > imputation) | Medium | Refined; benchmark needed |
| RQ1 | H1.2_A (mask + dt) | High | Confirmed; baseline |
| RQ1 | H1.1_B (encounter intensity) | Medium | Confirmed plausible; untested |
| RQ2 | H2.1_A (PISA AUPRC >=0.85) | High | Refined; Plis 0.84 baseline |
| RQ2 | H2.2_A (uncurated -> false alerts) | High | Confirmed |
| RQ3 | H3.1_A (trees robust to missingness) | High | Confirmed; Oviedo 2024 |
| RQ3 | H3.1_B (trees competitive in sparse EHR) | High | Confirmed; DARE vs MedTimeline |
| RQ4 | H4.1_A (native irregular-time > impute) | Medium | Refined; small n in prior art |
| RQ5 | H5.1_B (meds dAUROC >=0.04) | High | Confirmed; DARE +0.03, MedTimeline +0.05 |
| RQ5 | H5.2_B (adherence uncertainty) | High | New -- zero prior art |
| RQ6 | H6.1 (conformal 90% coverage) | High | Confirmed; Contreras 89.7% |
| RQ6 | H6.2 (selective prediction AUROC >=0.85) | Medium | Refined; Jovanovic 0.87 (n=12) |
| RQ7 | H7.1_A (lead time + density) | High | Confirmed; Shin/Wang achieved |
| RQ7 | H7.1_B (Track B tiered warnings) | Medium | New -- no prior art |
| RQ8 | PDC/MPR as uncertainty features | High | New -- HIGH novelty |
| RQ9 | Prescription!=ingestion PGM | High | New -- HIGH novelty |
| RQ10 | Multi-site transportability | Medium | New -- MEDIUM novelty |
| RQ11 | Unified missingness taxonomy | Medium | New -- MEDIUM novelty |
| RQ12 | India cohort feasibility | Low | Gated -- D-016 blocker |

---

## 5. Deferred / Gated Questions

| Original RQ | Disposition | Reason |
|-------------|-------------|--------|
| RQ4 (Cross-track fusion value) | GATED | Prerequisite 5.1 unmet (no unified CGM+EHR cohort); N-X2 LOW confidence |
| Task D (Complications) | DEFERRED | Exploratory only; requires >=3 yr follow-up; SIDIAP/DIAMOND access needed |
| "Universal algorithmic novelty" | ABANDONED | Evidence shows components exist; novelty = integration + clinical engineering |

---

## 6. Updated Acceptance Criteria (Per Revised RQs)

| RQ | Primary Metric | Target | Gate |
|----|----------------|--------|------|
| RQ1 | MAE reduction (CT vs impute) | p<0.01 Wilcoxon | V2-P28 |
| RQ2 | PISA AUPRC | >=0.85 multi-sensor | V2-P33 |
| RQ3 | Clinical safety (Clarke A+B) | >=98% all quality tiers | V2-P24 |
| RQ4 | MAE reduction (native vs impute) | p<0.01 Wilcoxon | V2-P28 |
| RQ5 | dAUROC (meds+adherence vs labs) | >=0.04, p<0.001 | V2-P29 |
| RQ6 | ECE | <=0.05 | V2-P31 |
| RQ6 | PI coverage | >=90% +/-1.5% | V2-P31 |
| RQ6 | Abstention AUROC | >=0.85 | V2-P32 |
| RQ7 | Lead time (Track A) | >=20 min | V2-P41 |
| RQ7 | Alert density (Track A) | <=2.0/day | V2-P41 |
| RQ7 | Sensitivity 3-6mo (Track B) | >=80% | V2-P41 |
| RQ8 | dECE (PDC uncertainty) | >=0.02 improvement | V2-P29 |
| RQ9 | Sensitivity bounds | +/-20% non-adherence | V2-P29 |
| RQ10 | Adaptive conformal coverage | >=90% n_cal>=200 | V2-P35 |
| RQ11 | Ablation improvement | >=2% MAE/AUROC | V2-P20 |

---

End of Revised Research Questions. 12 RQs (7 revised, 5 new, 1 gated, 1 abandoned). Hypotheses mapped to V2 prompt gates.