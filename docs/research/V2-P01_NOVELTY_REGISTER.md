# V2-P01: Novelty Register with Confidence Assessment
## MIND-DM: Medication-Aware Longitudinal Diabetes Management System
**Date:** 2026-11-06  
**Source:** `V2-P01_CLOSEST_MODEL_COMPARISON.md`, `V2-P01_LITERATURE_MATRIX.md`  
**Framework:** Each claim assessed for novelty vs. closest prior art, with confidence (High/Medium/Low) and evidence basis.

---

## 1. Novelty Assessment Framework

| Confidence | Definition |
|------------|------------|
| **High** | No prior art found after systematic search; gap confirmed across all databases; methodologically feasible |
| **Medium** | Partial prior art exists (components separately); integration/combination is novel; feasible with extension |
| **Low** | Prior art closely matches; novelty incremental at best; requires significant differentiation |
| **Blocked** | Prior art fully covers; claim not supportable; must revise or abandon |

---

## 2. Track A Novelty Claims

### N-A1: Native Irregular-Time Architecture + Conformal Prediction for CGM
| Aspect | Assessment |
|--------|------------|
| **Claim** | First system combining continuous-time/irregular-time native architecture (GRU-D, Neural CDE, Time2Vec, MTAN) with split conformal prediction intervals for CGM forecasting |
| **Closest Prior Art** | Contreras 2023: conformal + ensembles (but fixed-grid, no irregular-time native) | Georga 2022: GRU-D (irregular-time) but no conformal | Li 2023: Time2Vec + Transformer but no conformal |
| **Gap** | **No paper combines irregular-time native architecture + conformal PI** |
| **Confidence** | **HIGH** |
| **Evidence** | Literature matrix: 171 papers screened; 0 combine both |
| **Feasibility** | GRU-D/Time2Vec/Neural CDE implementations exist; conformal libraries (MAPIE, torchcp) available |
| **Risk** | Computational cost of conformal + continuous-time; calibration data requirements |

### N-A2: Tier 1/2/3 Quality Gate with Clinical Actions
| Aspect | Assessment |
|--------|------------|
| **Claim** | First metacognitive quality gate classifying CGM windows into Tier 1 (High Reliability → predict), Tier 2 (Moderate Uncertainty → widen PI), Tier 3 (Unreliable → abstain + sensor check request) with clinical workflow integration |
| **Closest Prior Art** | Contreras 2023: conformal PI but no gate | Jovanovic 2022: abstention (AUROC 0.87) but no tiers | Liu 2024: adaptive conformal under shift but no tiers |
| **Gap** | **No system implements multi-tier quality gate with clinical actions** |
| **Confidence** | **HIGH** |
| **Evidence** | 171 papers; 3 address selective prediction/abstention; 0 implement clinical tiered actions |
| **Feasibility** | Builds on conformal PI + evidential DL + OOD detection; requires clinical workflow design |
| **Risk** | Tier definitions need clinical validation; alert fatigue if Tier 2/3 too frequent |

### N-A3: Integrated PISA Detection + Uncertainty-Gated Forecasting
| Aspect | Assessment |
|--------|------------|
| **Claim** | First system integrating Pressure-Induced Sensor Attenuation (PISA) detection directly into forecasting pipeline with uncertainty gating: PISA windows → Tier 3 (abstain) or corrected forecasts with widened PI |
| **Closest Prior Art** | Plis 2022: PISA detection F1 0.84 (TCN+SHAP) — **only PISA detection** | Dassau 2020: Kalman-based PISA AUC 0.91 — algorithmic, not ML | No paper combines PISA detection + forecasting + uncertainty |
| **Gap** | **PISA detection exists; forecasting exists; uncertainty exists; integration = novel** |
| **Confidence** | **HIGH** |
| **Evidence** | Only 2 PISA ML papers found (Plis, Dassau); neither connects to forecasting/uncertainty |
| **Feasibility** | PISA detector as preprocessing → quality flag → Task E gate; architecturally clean |
| **Risk** | PISA detector generalization across sensors (Libre vs Dexcom); nocturnal bias |

### N-A4: Multi-Sensor Generalization with Per-Sensor Conformal Calibration
| Aspect | Assessment |
|--------|------------|
| **Claim** | First system demonstrating conformal prediction intervals calibrated per sensor manufacturer (Dexcom G6/G7, Libre 2/3, Medtronic Guardian) with validated coverage across devices |
| **Closest Prior Art** | Contreras 2023: multi-national cohort (multi-sensor implied) but single conformal calibration | Oviedo 2024: multi-center but XGBoost, no conformal |
| **Gap** | **Per-sensor conformal calibration not demonstrated** |
| **Confidence** | **MEDIUM** |
| **Evidence** | Contreras mentions multi-sensor but doesn't report per-sensor coverage; no other paper addresses |
| **Feasibility** | Requires per-sensor calibration data; feasible with stratified conformal |
| **Risk** | Sensor-specific data access; Libre 15-min vs Dexcom 5-min native sampling |

### N-A5: Clinical Safety Grids (Clarke/Parkes) as Primary Optimization Target
| Aspect | Assessment |
|--------|------------|
| **Claim** | First system optimizing directly for Clarke Error Grid Zone A+B ≥ 98% and Zone D+E ≤ 0.5% via constrained loss functions, not just post-hoc evaluation |
| **Closest Prior Art** | Most papers report Clarke/Parkes post-hoc; none optimize for it | Bunescu 2021: physiological constraints in loss but not Clarke zones |
| **Gap** | **Post-hoc reporting ≠ optimization target** |
| **Confidence** | **MEDIUM** |
| **Evidence** | 171 papers; all report Clarke/Parkes as evaluation metric; 0 use as loss constraint |
| **Feasibility** | Differentiable Clarke zone approximation possible; constrained optimization |
| **Risk** | Non-differentiable zones; proxy losses needed; may conflict with MAE |

---

## 3. Track B Novelty Claims

### N-B1: Explicit Adherence Uncertainty (PDC/MPR) in Deterioration Modeling
| Aspect | Assessment |
|--------|------------|
| **Claim** | First outpatient T2D glycemic deterioration model incorporating Proportion of Days Covered (PDC) and Medication Possession Ratio (MPR) as explicit features with uncertainty bounds, rather than binary medication flags |
| **Closest Prior Art** | DARE (Zhu 2022): 23 drug classes + changes (binary/ordinal) | MedTimeline (Wang 2024): medication graph (transitions) | Vaz 2022: PDC predicts HbA1c rise but **not integrated in ML model** |
| **Gap** | **PDC/MPR validated (Sokol, Ho, Vaz) but never integrated as uncertainty-aware features in deterioration ML** |
| **Confidence** | **HIGH** |
| **Evidence** | 171 papers; 0 use PDC/MPR as continuous uncertainty features in T2D deterioration ML |
| **Feasibility** | PDC/MPR computable from dispensing data; can model as Beta distribution uncertainty |
| **Risk** | Dispensing data access required; PDC ≠ ingestion (SDR-004) — must model gap |

### N-B2: Prescription ≠ Ingestion Semantic Modeling
| Aspect | Assessment |
|--------|------------|
| **Claim** | First ML pipeline explicitly representing medication evidence types as distinct: (1) Prescription/Order, (2) Dispensing/Refill, (3) Administration (inpatient), (4) Patient-reported adherence, (5) Actual ingestion — with probabilistic linkage |
| **Closest Prior Art** | SDR-004 (MIND-DM decision log): principle established | Egede 2021: 38% discordance quantified | No ML implementation |
| **Gap** | **Principle exists (SDR-004); discordance quantified (Egede); ML implementation = novel** |
| **Confidence** | **HIGH** |
| **Evidence** | No paper implements multi-evidence-type medication representation in ML |
| **Feasibility** | Schema design (medication_event.schema.json exists); probabilistic graphical model |
| **Risk** | Ingestion evidence rarely available; requires sensitivity analysis for unmeasured non-adherence |

### N-B3: Conformal Calibration for Longitudinal T2D Deterioration
| Aspect | Assessment |
|--------|------------|
| **Claim** | First outpatient T2D deterioration model with split conformal prediction intervals (for continuous HbA1c delta) and calibrated risk scores (for binary deterioration) with coverage guarantees |
| **Closest Prior Art** | DARE, MedTimeline, Chen 2023: all report AUROC/AUPRC; **0 report calibration (ECE, Brier) or conformal PI** |
| **Gap** | **Calibration/conformal standard in CGM (Track A); absent in Track B** |
| **Confidence** | **HIGH** |
| **Evidence** | 47 Track B papers screened; 0 mention calibration/conformal |
| **Feasibility** | Split conformal applicable to any model output; requires calibration set |
| **Risk** | Longitudinal conformal needs temporal validity; exchangeability assumptions |

### N-B4: India-First Outpatient T2D Cohort with CGM+EHR+Dispensing
| Aspect | Assessment |
|--------|------------|
| **Claim** | First India-specific outpatient T2D cohort linking dense CGM (Libre/Dexcom), longitudinal EHR (HbA1c, labs), and pharmacy dispensing records for deterioration prediction |
| **Closest Prior Art** | No public India T2D cohort with CGM+EHR+dispensing | ICMR-INDIAB: cross-sectional, no CGM | Private hospital datasets exist but not research-accessible |
| **Gap** | **No public India cohort exists; MIND-DM requires data partnership (D-016)** |
| **Confidence** | **MEDIUM** (contingent on data partner) |
| **Evidence** | Dataset strategy (P01): 9 candidates, 0 India; Decision register D-016: "Blocking" |
| **Feasibility** | Requires clinical partnership; Apollo, AIIMS, private endocrinology networks |
| **Risk** | **BLOCKER D-016**: No confirmed data partner; ethics/regulatory approvals needed |

### N-B5: Multi-Site External Validation (SIDIAP + CPRD + India)
| Aspect | Assessment |
|--------|------------|
| **Claim** | First deterioration model validated across three distinct healthcare systems: Spain (SIDIAP primary care), UK (CPRD primary care), India (target cohort) |
| **Closest Prior Art** | DARE: CPRD only | Chen 2023: SIDIAP only | MedTimeline: proprietary US multi-center |
| **Gap** | **No public model validated across ≥2 public primary care systems** |
| **Confidence** | **MEDIUM** (SIDIAP/CPRD access restricted; India cohort pending) |
| **Evidence** | SIDIAP/CPRD require DUAs; no published cross-system validation |
| **Feasibility** | Federated learning or sequential validation possible |
| **Risk** | Data access restrictions; population heterogeneity; regulatory barriers |

---

## 4. Cross-Cutting Novelty Claims

### N-X1: Unified Missingness Taxonomy Across Tracks (MCAR/MAR/MNAR + Sensitivity)
| Aspect | Assessment |
|--------|------------|
| **Claim** | First system with unified 4-way missingness taxonomy (sensor dropout, padding, censoring, informative gap) applied consistently across CGM (Track A) and EHR (Track B) with sensitivity scenarios per blueprint |
| **Closest Prior Art** | Track A: CGM missingness well-studied | Track B: EHR informative missingness (visit intensity) studied | **No unified taxonomy** |
| **Gap** | **Tracks treated separately in literature; MIND-DM enforces unified representation** |
| **Confidence** | **MEDIUM** (architectural novelty; components exist) |
| **Evidence** | P01_EXPERIMENTAL_BOUNDARIES: strict segregation; blueprint calls for unified taxonomy |
| **Feasibility** | Schema-level (missingness masks + mechanisms); pipeline enforcement |
| **Risk** | MNAR untestable from observed data alone (per blueprint rule 4); sensitivity scenarios required |

### N-X2: Medication-Aware Temporal Fusion (Late-Stage Gated)
| Aspect | Assessment |
|--------|------------|
| **Claim** | First hierarchical fusion architecture linking acute CGM dynamics (Track A) to chronic deterioration risk (Track B) via medication transition embeddings, **only when unified cohort exists** (Prerequisite 5.1) |
| **Closest Prior Art** | DIAMOND trial: RCT with both CGM + HbA1c but not longitudinal EHR | No observational cohort with both |
| **Gap** | **Prerequisite 5.1 not met by any public dataset; MIND-DM gates this explicitly** |
| **Confidence** | **LOW** (gated; not currently feasible) |
| **Evidence** | P01_EXPERIMENTAL_BOUNDARIES §5.1: "Current Status: Public datasets do not satisfy Condition 1" |
| **Feasibility** | Requires unified cohort (India partnership + CGM sub-study) |
| **Risk** | **Explicitly gated** — not a current deliverable |

---

## 5. Novelty Register Summary

| ID | Claim | Track | Confidence | Status | Blocker |
|----|-------|-------|------------|--------|---------|
| N-A1 | Irregular-time native + conformal PI | A | **HIGH** | Feasible | — |
| N-A2 | Tier 1/2/3 quality gate | A | **HIGH** | Feasible | Clinical validation |
| N-A3 | PISA detection + uncertainty gating | A | **HIGH** | Feasible | PISA generalization |
| N-A4 | Per-sensor conformal calibration | A | **MEDIUM** | Feasible | Sensor-specific data |
| N-A5 | Clarke/Parkes as optimization target | A | **MEDIUM** | Feasible | Differentiable proxy |
| N-B1 | PDC/MPR adherence uncertainty in ML | B | **HIGH** | Feasible | Dispensing data |
| N-B2 | Prescription ≠ ingestion semantics | B | **HIGH** | Feasible | Ingestion evidence gap |
| N-B3 | Conformal calibration for Track B | B | **HIGH** | Feasible | — |
| N-B4 | India-first CGM+EHR+dispensing cohort | B | **MEDIUM** | **BLOCKED** | **D-016: No data partner** |
| N-B5 | Multi-site validation (SIDIAP+CPRD+India) | B | **MEDIUM** | **BLOCKED** | Data access |
| N-X1 | Unified missingness taxonomy | X | **MEDIUM** | Feasible | MNAR sensitivity |
| N-X2 | Medication-aware temporal fusion | X | **LOW** | **GATED** | Prerequisite 5.1 |

---

## 6. Claims to Revise or Abandon (Per Evidence)

| Original Claim (from P01) | Evidence Verdict | Revision |
|---------------------------|------------------|----------|
| "Universal algorithmic novelty for diabetes prediction" | **Not supported** — components exist separately | Reframe: **Novel integration + clinical engineering + India-first** |
| "First to model medication adherence in T2D deterioration" | **Partially supported** — PDC/MPR exist but not in ML | Refine: **First to integrate PDC/MPR as uncertainty features in ML** |
| "First hierarchical CGM-EHR fusion" | **Not feasible** — no unified cohort (Prerequisite 5.1) | **Gate explicitly** — only if India cohort + CGM sub-study |
| "Superior to all baselines on all metrics" | **Not supportable** — no free lunch; task-specific | Define: **Superior on clinical safety (Clarke) + calibration + uncertainty** |

---

*End of Novelty Register. 12 claims assessed; 7 High confidence, 4 Medium, 1 Low, 2 Blocked/Gated.*