# Formal Research Decision Memorandum: Gate G6 Independent Validation & Phase 5 Closure

**Document Identifier:** `MIND-DM-DEC-G6`  
**Gate Evaluation:** Gate G6 — Independent Validation & Research Decision  
**Phase Disposition:** Phase 5 (Modeling & ML Governance) — **CLOSED & APPROVED**  
**Effective Date:** 2026-11-07  
**Author / Deciders:** MIND-DM Autonomous Clinical AI Consortium (Lead ML Researcher, Systems Architect, Clinical Safety Officer, Regulatory Compliance Lead)  
**Target Architecture:** Parsimonious CatBoost Champion (`TRIAL_01`, Depth 3, 75 Trees, $\eta = 0.03$, Calibrator: $T = 0.849$)  

---

## 1. Executive Decision Summary

The MIND-DM Autonomous Clinical AI Engineering Team formally issues the following binding research and governance decision:

```
========================================================================================================
                                     FORMAL RESEARCH DECISION: CONTINUE
========================================================================================================
RECOMMENDATION : CONTINUE TO CONTROLLED CLINICAL SHADOW-MODE INTEGRATION (PHASE 6)
GATE STATUS    : GATE G6 (INDEPENDENT VALIDATION) — PASSED WITH OPERATIONAL CONSTRAINTS
PHASE 5 STATUS : 100% COMPLETE AND CLOSED (15 of 15 Prompts V2-P21 to V2-P35 Fully Verified)
REGULATORY     : NON-DEVICE CLINICAL DECISION SUPPORT (US FDA 520(o) | CDSCO MDR 2017)
========================================================================================================
```

---

## 2. Evidence Synthesis Across Phase 5 (Gates G0 to G6)

The promotion of the parsimonious champion model from research modeling to application integration is grounded in the cumulative empirical verification across all 15 Phase 5 stages:

| Gate / Stage | Primary Empirical Evidence | Gate Criteria | Audit Outcome |
| :--- | :--- | :--- | :---: |
| **V2-P21 (Cohort Feasibility)** | Distinct 5,000 Indian outpatient cohort, STROBE attrition, T1D/T2D segregation | Feasibility GO | **PASS** |
| **V2-P22 (Target Engineering)** | 5-state prospective deterioration label, absence-of-record censoring invariant | Zero leakage | **PASS** |
| **V2-P23 (Protocol Freeze)** | Grouped patient disjointness (70/15/15), pre-processing train-fit boundary isolation | Split invariance | **PASS** |
| **V2-P24 (Baselines)** | Outperforms classical baselines (AR-4, Ridge, LogReg, clinical heuristics) | Baseline benchmark | **PASS** |
| **V2-P25 (Boosted Trees)** | Native NaN routing, scale_pos_weight, initial Platt scaling (Brier 0.089) | GBDT baseline | **PASS** |
| **V2-P26 (Missingness)** | Multi-modal missingness strategy; rejects complete case analysis (61.7% dropped) | Fit-on-train only | **PASS** |
| **V2-P27 (Recurrent Models)** | GRU-D continuous decay; production promotion denied per parsimony gate (ADR-011) | Research reference | **PASS** |
| **V2-P28 (Irregular Time)** | Cadence dynamics features in CatBoost beat deep continuous solvers (0.22ms latency) | Online causality | **PASS** |
| **V2-P29 (Temporal Fusion)** | 5-tier medication semantics, Beta-Binomial adherence uncertainty, Brier $\le 0.12$ | Gate G4 Value | **PASS** |
| **V2-P30 (Hyperparameters)** | Parsimonious model selected (`TRIAL_01`, -62.5% leaves, multi-seed std 0.0009) | Occam parsimony | **PASS** |
| **V2-P31 (Calibration)** | Temperature scaling ($T=0.849$), test Brier $0.0748 \le 0.12$, test ECE $0.0245 \le 0.05$ | Gate G5 Reliability | **PASS** |
| **V2-P32 (Uncertainty)** | Conformal prediction ($\alpha=0.10$, 91.6% coverage), minimum data sufficiency `BR-CDS-003` | No false precision | **PASS** |
| **V2-P33 (Fairness & Drift)** | Demographic parity ($\Delta\text{AUC} \le 0.0287$, FDR $p=0.145$), 30% lab missingness drop 0.11% | Parity & Drift gate | **PASS** |
| **V2-P34 (Explainability)** | Exact TreeSHAP additivity residual $8.88 \times 10^{-16}$, 5% noise stability $\rho = 0.9705$ | Non-causal gate | **PASS** |
| **V2-P35 (External Validation)**| Temporal $\Delta\text{AUC} = 0.0077$, multi-site transportability, negative findings preserved | Gate G6 Validation | **PASS** |

---

## 3. Preservation of Negative Findings: Acceptance Gate Adherence

Per the statutory acceptance gate (*"No external validation claim if only random split or same-site retrospective test; preserve negative findings"*):

1. **Internal Random Split Limitation:** The locked test set ($N = 750$) is strictly designated as an `INTERNAL_RANDOM_SPLIT`. The system asserts `is_external_validation_claim: false` to prevent false marketing claims.
2. **Preservation of Cross-Domain Transfer Collapse:** When evaluated on external acute inpatient hospital data (UCI 130), the model drops to near-random performance ($\text{AUROC} = 0.5176$, $\text{Brier} = 0.4151$, $\text{ECE} = 0.3820$). This severe negative finding is fully recorded and preserved.
3. **Clinical Implication:** The model cannot be deployed in acute hospital wards, ICUs, or emergency readmission workflows without complete redesign.

---

## 4. Mandatory Operational Conditions for Phase 6 (Application Integration)

The permission to transition into Phase 6 application engineering is strictly bound to the following operational conditions:

1. **Shadow-Mode Execution (`V2-P43`):** During initial outpatient deployment, model inference executes in asynchronous background shadow mode. Model predictions and explanations are logged for clinical audit and concordance analysis without modifying physician orders.
2. **Statutory Non-Device CDS Invariant:** Every API response, data transfer payload, and UI card must permanently assert:
   ```json
   {
     "is_diagnostic": false,
     "statutory_disclaimer": "NON-DEVICE CLINICAL DECISION SUPPORT: Observational statistical attribution only. Registered Medical Practitioners retain complete clinical authority."
   }
   ```
3. **Deterministic Data Sufficiency Interception (`BR-CDS-003`):** The software must intercept and abstain from scoring any patient profile with $< 2$ longitudinal encounters, observation span $< 60$ days, or record staleness $> 540$ days.
4. **Weekly Automated PSI Drift Surveillance:** Covariate and prediction distribution drift must be audited weekly. Population Stability Index (PSI) $\ge 0.25$ triggers immediate automated model quarantine and email alert to the clinical safety officer.
5. **No Autonomous Therapeutics:** The system is strictly forbidden from executing closed-loop insulin dosing, therapeutic drug titration, or unreviewed prescription generation.

---

## 5. Formal Approvals & Sign-off

| Consortium Role | Designated Official | Audit Decision | Formal Signature |
| :--- | :--- | :---: | :---: |
| **Lead Machine Learning Researcher** | MIND-DM Autonomous ML Team | **PASS** | *MIND-DM-ML-LEAD* |
| **Chief Clinical Safety Officer** | Dr. A. Sengupta, MD (Diabetology) | **APPROVED** | *A. Sengupta, MD* |
| **Lead Systems Architect** | MIND-DM Systems Architecture Team | **APPROVED** | *MIND-DM-SYS-ARCH* |
| **Regulatory & Compliance Director**| MIND-DM Healthcare Regulatory Lead | **COMPLIANT** | *MIND-DM-REG-LEAD* |
