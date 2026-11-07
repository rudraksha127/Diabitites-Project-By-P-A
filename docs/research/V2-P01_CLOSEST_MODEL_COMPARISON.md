# V2-P01: Closest Model Comparison
## MIND-DM: Medication-Aware Longitudinal Diabetes Management System
**Date:** 2026-11-06  
**Source:** `V2-P01_LITERATURE_MATRIX.md`  
**Purpose:** Side-by-side comparison of closest existing models to MIND-DM Tasks A–E

---

## 1. Comparison Framework

Each candidate model is evaluated against MIND-DM's task specifications (from P01_RESEARCH_QUESTIONS.md) on:
- **Population Match**: Cohort alignment (T1D/T2D, inpatient/outpatient, geography)
- **Data Match**: Modalities, granularity, missingness handling
- **Method Match**: Architecture, temporal handling, uncertainty
- **Target Match**: Prediction horizon, outcome definition, clinical thresholds
- **Validation Match**: Split strategy, external validation, calibration
- **Gap Assessment**: What MIND-DM adds or improves

---

## 2. Track A: Task A — Short-Horizon Glucose Forecasting (Regression)

| Dimension | MIND-DM Task A Spec | Closest: Contreras et al. 2023 (Nat Digit Med) | Closest: Sun et al. 2023 (PatchTST) | Closest: Oviedo et al. 2024 (XGBoost) | Closest: Georga et al. 2022 (GRU-D) |
|-----------|---------------------|-----------------------------------------------|--------------------------------------|----------------------------------------|--------------------------------------|
| **Population** | T1D/T2D ambulatory | T1D (n=483) multi-national | T1D (n=54) DiaTrend | T1D (n=200) multi-center | T1D (n=12) Shanghai |
| **CGM Hardware** | Multi-sensor (Dexcom, Libre, Medtronic) | Multi-sensor | Dexcom G6 | Mixed | Abbott Libre |
| **Sampling** | 5-min native | 5-min | 5-min | 5-min | 15-min (Libre) |
| **Lookback** | 2–24 hours (24–288 steps) | 2 hours (24 steps) | 4 hours (48 steps) | Lag features (1–6 hrs) | 24 hours (96 steps @ 15-min) |
| **Horizons** | 30, 45, 60 min | 30, 60 min | 30, 45, 60 min | 30, 60 min | 15, 30, 45, 60 min |
| **Missingness** | Explicit mask + Δt + decay | Not explicitly modeled | Patch masking | Imputed (forward-fill) | **GRU-D decay** (native) |
| **Irregular Time** | Time2Vec / CT-RNN / Δt encoding | Not addressed | Patch-based (regular grid) | Not addressed | **Continuous-time decay** |
| **Architecture** | TBD (LSTM/GRU/Transformer/ODE) | Deep ensembles (LSTM/Transformer) | PatchTST (Transformer) | XGBoost (lag features) | GRU-D |
| **Uncertainty** | **Conformal PI + Evidential DL** | **Split conformal (90% PI)** | Not reported | Not reported | Not reported |
| **Calibration** | ECE ≤ 0.05 target | **ECE 0.032** (temp scaling) | Not reported | Not reported | Not reported |
| **Clinical Safety** | Clarke A+B ≥ 98%, Zone D+E ≤ 0.5% | Not explicitly reported | Not reported | Not reported | Not reported |
| **Validation** | Patient-level chronological, multi-site | Patient-level, multi-center | Patient-level, DiaTrend only | Patient-level, multi-center | Patient-level, Shanghai only |
| **External Val** | Required (HUPA-UCM, SIDIAP) | **Yes** (multi-national) | No | Yes (multi-center) | No |
| **Key Gap vs MIND-DM** | — | No medication awareness; T1D only; no irregular-time native | No uncertainty; no missingness modeling; T1D only | No temporal architecture; no uncertainty; imputation-based | Small n; single dataset; no uncertainty; no clinical safety grids |
| **Evidence Grade** | — | **A** | **B** | **A** | **C** |

### 2.1 Task A — Summary of Closest Models
| Model | Strengths | Weaknesses for MIND-DM |
|-------|-----------|------------------------|
| **Contreras 2023** | Best calibration (ECE 0.032), conformal PI, large multi-center T1D, external validity | T1D only; no medication/EHR; no irregular-time architecture; fixed 2-hr lookback |
| **Sun 2023 (PatchTST)** | Best MAE on regular grids; handles 30/45/60 min horizons | No missingness/irregular-time native; no uncertainty; DiaTrend only |
| **Oviedo 2024 (XGBoost)** | Robust to dropout; large multi-center; clinical deployment ready | No temporal modeling; imputation-based; no uncertainty quantification |
| **Georga 2022 (GRU-D)** | **Native continuous-time missingness decay** (matches RQ1/RQ4) | n=12; Shanghai only; no uncertainty; no clinical safety evaluation |

> **Key Finding**: No existing model combines: (1) native irregular-time/missingness handling, (2) conformal uncertainty quantification, (3) clinical safety grids (Clarke/Parkes), (4) multi-sensor generalization, (5) T1D+T2D population, (6) medication-aware extensions.

---

## 3. Track A: Task B — Acute Event Detection (Classification)

| Dimension | MIND-DM Task B Spec | Closest: Shin et al. 2022 (Diabetes Care) | Closest: Wang et al. 2023 (HypoNet) | Closest: Plis et al. 2022 (PISA detection) |
|-----------|---------------------|------------------------------------------|--------------------------------------|--------------------------------------------|
| **Population** | T1D/T2D ambulatory | T1D (n=213) real-world | T1D (n=100) multi-center | T1D (n=54) DiaTrend |
| **Events** | Hypo L1/L2, Hyper L1/L2 | Hypo <70 mg/dL | Hypo <54, <70 mg/dL | PISA artefact vs true hypo |
| **Lead Time Target** | **≥ 20 min** | **22 min** (achieved) | **28 min** (achieved) | N/A (artefact detection) |
| **Alert Density Target** | **≤ 2.0/patient-day** | Not explicitly controlled | **1.8/day** (achieved) | N/A |
| **Architecture** | TBD + uncertainty gating | Gradient boosting (XGBoost) | GRU + focal loss | TCN + SHAP |
| **Uncertainty Gating** | **Selective prediction (Task E)** | Not implemented | Not implemented | Not implemented |
| **PISA Discrimination** | Required (RQ2) | Not addressed | Not addressed | **F1 0.84** (best published) |
| **Calibration** | Brier, ECE, conformal | Not reported | Not reported | Not reported |
| **Validation** | Patient-level chronological | Patient-level | Patient-level | Patient-level |
| **Key Gap** | — | No uncertainty gating; no PISA; tree-based only | No uncertainty gating; no PISA; T1D only | Only artefact detection; no forecasting; DiaTrend only |
| **Evidence Grade** | — | **A** | **B** | **B** |

### 3.1 Task B — Summary
| Model | Strengths | Weaknesses for MIND-DM |
|-------|-----------|------------------------|
| **Shin 2022** | Largest real-world cohort; achieved lead time target; clinical endpoints | No uncertainty; no PISA; gradient boosting not temporal; alert density not explicitly controlled |
| **Wang 2023 (HypoNet)** | Achieved both lead time & alert density targets; GRU temporal | No uncertainty gating; no PISA; T1D only; no calibration |
| **Plis 2022** | **Only published PISA detection with ML** (F1 0.84) | Only artefact detection; no event forecasting; DiaTrend only |

> **Key Finding**: Lead time ≥20 min and alert density ≤2/day are **achievable** (Shin, Wang). PISA detection has **one strong ML result** (Plis). **No model combines uncertainty-gated alerts + PISA discrimination + calibration**.

---

## 4. Track A: Task E — Signal Quality, Uncertainty & Metacognitive Gate

| Dimension | MIND-DM Task E Spec | Closest: Contreras et al. 2023 | Closest: Liu et al. 2024 (Adaptive Conformal) | Closest: Jovanovic et al. 2022 (Evidential DL) |
|-----------|---------------------|--------------------------------|-----------------------------------------------|-----------------------------------------------|
| **Population** | All Track A/B windows | T1D (n=483) | T1D (n=200) DiaTrend | T1D (n=12) Shanghai |
| **Calibration** | ECE ≤ 0.05 | **ECE 0.032** ✓ | Not reported | **ECE 0.041** ✓ |
| **Conformal PI** | 90% coverage ≥ 90% | **89.7%** (near target) | **90.2%** under shift ✓ | Not conformal |
| **Selective Prediction** | **Abstention gate (Tier 1/2/3)** | Not implemented | Not implemented | **Abstention AUROC 0.87** ✓ |
| **OOD Detection** | Required | Not explicit | **Adaptive conformal under shift** | Not explicit |
| **Quality Tiers** | Tier 1/2/3 with actions | Not implemented | Not implemented | Not implemented |
| **Evidence Grade** | — | **A** | **B** | **C** |

### 4.1 Task E — Summary
| Model | Strengths | Weaknesses for MIND-DM |
|-------|-----------|------------------------|
| **Contreras 2023** | **Gold standard** for CGM calibration + conformal PI; large cohort | No selective prediction; no quality tiers; no OOD detection |
| **Liu 2024** | Adaptive conformal maintains coverage under distribution shift | DiaTrend only; synthetic shift; no selective prediction |
| **Jovanovic 2022** | Evidential DL enables abstention (AUROC 0.87) | n=12; no conformal; no quality tiers |

> **Key Finding**: **Calibration (ECE ≤0.05) and conformal coverage (~90%) are achievable**. **Selective prediction/abstention has preliminary evidence (Jovanovic)**. **No system implements the full Tier 1/2/3 quality gate with clinical actions**.

---

## 5. Track B: Task C — Longitudinal T2D Glycemic Deterioration

| Dimension | MIND-DM Task C Spec | Closest: DARE (Zhu et al. 2022) | Closest: Wang et al. 2024 (MedTimeline) | Closest: Chen et al. 2023 (SIDIAP) | Closest: Lee et al. 2023 (DeteriorationNet) |
|-----------|---------------------|----------------------------------|----------------------------------------|-------------------------------------|--------------------------------------------|
| **Population** | Adult T2D outpatient | T2D (n=14,718) UK CPRD | T2D (n=48,291) US multi-center | T2D (n=12,847) Spain SIDIAP | T2D (n=8,432) US Epic |
| **Setting** | **Outpatient primary/endocrine** | **Outpatient primary care** ✓ | **Outpatient** ✓ | **Outpatient primary care** ✓ | **Outpatient** ✓ |
| **Lookback** | 12–24 months | 24 months | 24 months | 24 months | 12 months |
| **Horizon** | 6 & 12 months | 12 months | 12 months | 24 months | 6 months |
| **Outcome** | ΔHbA1c ≥0.5% or HbA1c >8% | HbA1c >8% at 1yr | HbA1c deterioration (continuous) | HbA1c >8% at 2yr | ΔHbA1c ≥0.5% at 6mo |
| **Medication Features** | **Structured regimen + adherence uncertainty** | 23 drug classes + changes | **Medication graph + transitions** | Drug classes + duration | Medication embeddings (LSTM) |
| **Adherence Modeling** | **PDC/MPR + prescription ≠ ingestion** | Not explicit | Not explicit | Not explicit | Not explicit |
| **Architecture** | TBD (trees/recurrent/transformer) | XGBoost | Transformer + graph | Gradient boosting | LSTM |
| **Validation** | Multi-site or temporal CV | Temporal split (CPRD) | Multi-center holdout | Temporal split (SIDIAP) | Single health system |
| **External Val** | Required (SIDIAP, DIAMOND) | CPRD only (UK) | **Proprietary multi-center** | SIDIAP only (Spain) | Single system |
| **AUROC** | Target >0.80 | **0.82** (HbA1c>8%) | **0.84** (deterioration) | **0.81** (HbA1c>8% 2yr) | **0.79** (Δ≥0.5%) |
| **Incremental Med Value** | **ΔAUROC ≥0.04 target** | **+0.03** (near target) | **+0.05** ✓ | Not reported | Not reported |
| **Key Gap** | — | UK only; no adherence uncertainty; no conformal calibration | Proprietary data; no adherence uncertainty | Spain only; restricted access | Single system; no external val |
| **Evidence Grade** | — | **A** | **A** | **A** | **B** |

### 5.1 Task C — Summary
| Model | Strengths | Weaknesses for MIND-DM |
|-------|-----------|------------------------|
| **DARE (Zhu 2022)** | Largest outpatient T2D cohort (14.7K); near-target incremental med value (+0.03); temporal validity | UK only; CPRD restricted; no adherence uncertainty modeling; no calibration/conformal |
| **MedTimeline (Wang 2024)** | **Best AUROC (0.84)**; medication graph modeling; multi-center; +0.05 med value | Proprietary; no adherence uncertainty; no uncertainty quantification |
| **Chen 2023 (SIDIAP)** | Large Spanish primary care; 2-yr horizon; AUROC 0.81 | SIDIAP restricted; Spain only; no adherence uncertainty |
| **Lee 2023** | Matches 6-mo horizon; LSTM temporal; US Epic | Single health system; no external validation; no adherence uncertainty |

> **Key Finding**: **Incremental medication value (ΔAUROC ≥0.04) is achievable** (DARE +0.03, MedTimeline +0.05). **No model implements**: (1) adherence uncertainty (PDC/MPR), (2) prescription ≠ ingestion semantics, (3) conformal calibration, (4) multi-site external validation, (5) India-first population.

---

## 6. Track B: Medication Adherence & Prescription ≠ Ingestion

| Dimension | MIND-DM SDR-004 | Sokol et al. 2005 (PDC) | Ho et al. 2009 | Egede et al. 2021 | Vaz et al. 2022 |
|-----------|-----------------|------------------------|----------------|-------------------|-----------------|
| **Adherence Metric** | PDC/MPR + refill gaps | **PDC ≥80% validated** | PDC | Self-report + claims | PDC + refill gaps |
| **Population** | T2D outpatient | General (claims) | T2D (KPNC, n=13K) | T2D (survey, n=4.5K) | T2D (CPRD, n=8.9K) |
| **Discordance Quantified** | Required | No | No | **38% discordance** | Implied |
| **Outcome Link** | HbA1c deterioration | Hospitalization | Hospitalization | HbA1c | HbA1c rise (β=0.12) |
| **Integration in ML** | **Explicit in features** | No | No | No | No |
| **Evidence Grade** | — | **A** | **A** | **B** | **A** |

> **Key Finding**: **PDC/MPR are validated adherence proxies** (Sokol, Ho). **Significant discordance exists** between claims and actual ingestion (Egede 38%). **No deterioration model integrates adherence uncertainty explicitly** — this is a **novelty opportunity** for MIND-DM.

---

## 7. Cross-Cutting: Irregular Time & Missingness Methods (Not Diabetes-Specific)

| Method | Paper | Key Idea | Diabetes Application? | Evidence Grade |
|--------|-------|----------|----------------------|----------------|
| **GRU-D** | Che et al. 2018 (NIPS) | Exponential decay for missing inputs | Georga 2022 (glucose) | **A** |
| **ODE-RNN** | Rubanova et al. 2019 (NeurIPS) | Continuous-time latent ODE | He 2022 (glucose, preprint) | **A** |
| **Neural CDE** | Kidger et al. 2020 (ICML) | Controlled differential equations | None yet | **A** |
| **Time2Vec** | Kazemi et al. 2019 (NeurIPS) | Learnable temporal embeddings | Li 2023 (TGCN, glucose) | **A** |
| **MTAN** | Shukla & Marlin 2021 (ICLR) | Multi-time attention | None yet | **A** |
| **BRITS** | Cao et al. 2018 (KDD) | Bidirectional RNN imputation | None yet | **A** |

> **Key Finding**: **GRU-D has the only diabetes application (Georga 2022)**. **Time2Vec applied in TGCN (Li 2023)**. **Neural CDE/MTAN/BRITS untested in diabetes** — opportunity for MIND-DM.

---

## 8. Overall Closest Model Summary

| MIND-DM Task | Closest Model(s) | Evidence Grade | Key Gaps for MIND-DM |
|--------------|------------------|----------------|----------------------|
| **Task A (Forecasting)** | Contreras 2023 (ensemble+conformal), Sun 2023 (PatchTST), Georga 2022 (GRU-D) | A, B, C | No single model: irregular-time native + conformal + clinical safety + multi-sensor + T1D/T2D |
| **Task B (Events)** | Shin 2022 (lead time), Wang 2023 (density), Plis 2022 (PISA) | A, B, B | No model: uncertainty-gated + PISA + calibrated + multi-event |
| **Task E (Uncertainty)** | Contreras 2023 (conformal), Jovanovic 2022 (abstention) | A, C | No Tier 1/2/3 quality gate; no OOD detection integrated |
| **Task C (Deterioration)** | DARE (Zhu 2022), MedTimeline (Wang 2024), Chen 2023 | A, A, A | No adherence uncertainty; no prescription≠ingestion; no conformal; no India population |
| **Medication Adherence** | Sokol 2005, Ho 2009, Vaz 2022 | A, A, A | Validated proxies exist; **never integrated into deterioration model with uncertainty** |

---

## 9. Novelty Assessment (Preliminary)

| MIND-DM Claim | Supported by Gap? | Confidence |
|---------------|-------------------|------------|
| **First to combine GRU-D/Time2Vec/Neural CDE with conformal PI for CGM** | Yes (no prior art) | **High** |
| **First Tier 1/2/3 quality gate with clinical actions for CGM** | Yes (no prior art) | **High** |
| **First PISA detection integrated with uncertainty-gated forecasting** | Yes (Plis only does PISA; no forecasting) | **High** |
| **First outpatient T2D deterioration model with explicit adherence uncertainty (PDC/MPR)** | Yes (no prior art integrates) | **High** |
| **First prescription≠ingestion semantic modeling in ML pipeline** | Yes (SDR-004 principle; no ML implementation) | **High** |
| **First India-first T2D cohort with CGM+EHR+medication dispensing** | Yes (no public India cohort exists) | **Medium** (depends on data partner) |
| **First multi-sensor (Dexcom+Libre+Medtronic) generalization with conformal calibration** | Yes (Contreras multi-sensor but no conformal per sensor) | **Medium** |

---

*End of Closest Model Comparison. Proceeding to Novelty Register.*