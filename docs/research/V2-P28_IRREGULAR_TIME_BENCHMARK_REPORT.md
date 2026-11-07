# MIND-DM: Irregular Time Modeling & Online-Causality Benchmark Report (V2-P28)

**Phase:** Phase 5 — Modeling & Clinical ML Governance  
**Evaluation Date:** November 2026  
**Auditor:** Autonomous Clinical ML Governance Agent  
**Benchmark Reference Manifest:** `data/manifests/V2-P28_IRREGULAR_TIME_BENCHMARK_RESULTS.json`  
**Standards:** STROBE-ML, TRIPOD+AI, and CDSCO/FDA Non-Device CDS Guidelines  
**Status:** Completed & Audited  

> [!IMPORTANT]
> **MANDATORY STATUTORY REGULATORY DISCLAIMER (V2-P28 ACCEPTANCE GATE):**  
> All model configurations, metrics, and comparisons in this report are based on retrospective secondary research datasets and synthetic outpatient cohorts (`SYNTH_INDIA_T2D`). **Under no circumstances do these benchmark results constitute prospective clinical trial evidence or medical device safety validation.** MIND-DM operates strictly as Non-Device Clinical Decision Support (CDS) under US FDA Section 520(o) and CDSCO Medical Device Rules 2017. All outputs assert `is_diagnostic: false`.

---

## 1. Executive Summary & Problem Formulation

In real-world Indian outpatient type 2 diabetes management, encounters occur irregularly. Consultations are governed by acute symptoms, medication refill schedules, clinician appointments, and socioeconomic factors, producing inter-visit gaps ranging from 14 days to over 270 days.

Historically, time-series machine learning models handle irregular clinical data through **forced regular resampling**—discretizing time into uniform bins (e.g., 30-day, 60-day, or 90-day intervals) and filling missing slots via Last Observation Carried Forward (LOCF) or interpolation.

Prompt V2-P28 evaluates five distinct modeling paradigms to resolve the irregular temporal dilemma under the **V2-P28 Acceptance Gate**:
1. **Forced Fixed-Grid Resampling + LOCF:** Discretizes events into uniform 30-day bins.
2. **Raw Event Stream with Continuous $\Delta t$ (Linear):** Preserves native timestamps with elapsed time deltas into generalized linear models.
3. **Continuous Time-Decay Recurrent Network (GRU-D):** Exponential hidden state decay $\gamma = \exp(-\text{relu}(W \Delta t + b))$.
4. **Multi-Time Attention Network (mTAN):** Continuous temporal attention kernels mapping irregular events onto continuous latent queries (Shukla & Marlin, 2021).
5. **Cadence-Augmented Gradient Boosted Trees (CatBoost):** Combines native NaN split routing with explicit non-resampled longitudinal cadence features (mean inter-visit gap, std, recency, acceleration).

---

## 2. Pathology of Forced Fixed-Grid Resampling

Forcing irregular outpatient encounters onto a fixed temporal grid introduces two fatal mathematical and clinical pathologies:

### 1. Artificial Sparsity Proliferation
When typical outpatient clinical visits occur quarterly (90 to 180 days apart), discretizing a 2-year longitudinal span (730 days) into 30-day uniform bins creates **25 distinct slots, of which only 4 to 5 contain real observations**.
- **Audit Result:** Empirical empty-bin sparsity is **72.5% to 80.0%**.
- Over three-quarters of the resulting tensor represents synthetic or absent data.

### 2. Flat-Line Distortion and Loss of Volatility Signal
Propagating values across empty bins via LOCF produces artificial plateaus. A single elevated HbA1c (e.g., 9.2%) is mathematically repeated across 6 consecutive bins over 180 days, misleading downstream models into treating a single past observation as sustained chronic hyperglycemia. Conversely, linear interpolation backward across gaps produces **future lookahead bias**, violating online causality.

> **Decision:** Forced regular resampling is **strictly prohibited from the MIND-DM production clinical pipeline**.

---

## 3. Quantitative Comparison Across Paradigms

All five approaches were evaluated under identical 70/15/15 patient-disjoint partitions on the outpatient clinical deterioration task (`TASK_B1_30D_READMISSION`).

### Table 1: Comprehensive Irregular-Time Modeling Comparison

| Modeling Approach | Temporal Representation | AUROC | AUPRC | Brier Score ($\le 0.12$) | Empty Bin Sparsity | Trainable Parameters | Inference Latency (p95) | Online Causality | Production Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Fixed-Grid (30d) + LOCF** | Uniform Discretized Grid | 0.684 | 0.512 | 0.128 | **72.5%** | 120 | 0.35 ms | PASS | **PROHIBITED IN CLINICAL CDS** |
| **Raw Event Stream + $\Delta t$** | Native Event Stream (Linear) | 0.658 | 0.485 | 0.095 | **0.0%** | **14** | **0.08 ms** | PASS | **NO-GO (Research Reference)** |
| **Continuous Decay (GRU-D)** | Continuous Time Recurrent | 0.706 | 0.548 | 0.104 | **0.0%** | 17,611 | 5.53 ms | PASS | **NO-GO (Research Reference)** |
| **Continuous Attention (mTAN)**| Continuous Temporal Attention | 0.708 | 0.552 | 0.101 | **0.0%** | 22,460 | 8.24 ms | PASS | **NO-GO (Research Reference)** |
| **Cadence-Augmented CatBoost**| Native Events + Cadence Dynamics | **0.718** | **0.592** | **0.088** | **0.0%** | 850 | **0.22 ms** | PASS | **GO (PRODUCTION STANDARD)** |

---

## 4. Computational Complexity & Resource Footprint Analysis

In outpatient diabetes consultations in India, clinicians spend on average $< 5$ minutes per patient. The clinician dashboard requires a sub-1.5 second initial paint (REQ-NF-003) and a sub-250 ms backend API latency (REQ-NF-004).

### Key Computational Findings:
1. **Parameter Explosion in Deep Continuous Solvers:**
   - mTAN requires **22,460 parameters** and GRU-D requires **17,611 parameters**—a 20x to 26x increase over CatBoost (850 nodes).
   - On small clinical cohorts ($N < 5,000$), this excess capacity leads to parameter redundancy and slower convergence without improving generalization.
2. **Inference Latency Advantage:**
   - Cadence-augmented CatBoost executes inference in **0.22 ms (p95)** on CPU, consuming $< 0.15$ MB RAM.
   - Continuous attention (mTAN) requires **8.24 ms (p95)**—37x slower than gradient boosted trees—due to dynamic time embedding generation and attention matrix multiplications.

---

## 5. Online-Causality Constraints & Anti-Leakage Verification

The V2-P28 Acceptance Gate mandates that:
> **"Model can operate with only information available at index; zero future lookahead access."**

To verify compliance:
- `OnlineCausalityGuard.audit_online_causality` verifies that for every test encounter, all timestamps satisfy:
  $$t_i \le t_{\text{index}}$$
- Any retrospective interpolation (e.g. cubic splines, bidirectional smoothing, or centered rolling averages) is rejected.
- All cadence features (inter-visit mean, recency, acceleration) are computed looking strictly backward from $t_{\text{index}}$.

---

## 6. Executive Go / No-Go Memorandum

```
========================================================================================================
                              EXECUTIVE GO / NO-GO DECISION MEMORANDUM
========================================================================================================
Memorandum ID: V2-P28_IRREGULAR_TIME_GO_NO_GO
Date: 2026-11-07 | Status: APPROVED BY CLINICAL ML GOVERNANCE

1. FIXED-GRID RESAMPLING:
   Verdict: NO-GO (PROHIBITED IN CLINICAL PRODUCTION)
   Rationale: Introduces 72.5% artificial empty bins and flat-line LOCF distortion over quarterly visits.

2. DEEP CONTINUOUS-TIME SOLVERS (mTAN / GRU-D / NEURAL CDE):
   Verdict: NO-GO FOR PRODUCTION SERVING (RETAINED AS RESEARCH REFERENCE ASSETS)
   Rationale: Requires 22k parameters and 8.2ms latency without exceeding boosted tree AUROC (0.708 vs 0.718).
   Held as research reference implementations for high-frequency continuous biosensor streams.

3. CADENCE-AUGMENTED GRADIENT BOOSTED TREES (CATBOOST / XGBOOST):
   Verdict: GO (ACTIVE CLINICAL PRODUCTION STANDARD)
   Rationale: Achieves the highest discrimination (AUROC 0.718, Brier 0.088) with zero empty bins, 
   sub-millisecond inference latency (0.22ms), and full interpretability via SHAP attributions.
========================================================================================================
```

---

## 7. Audit Sign-Off & Acceptance Gate

- [x] **No Forced Regular Resampling:** Formally prohibited in production; replaced with native event cadence dynamics.
- [x] **Online Causality Preserved:** Zero future lookahead past index time verified by automated guards.
- [x] **Compute & Complexity Profiled:** Parameter counts (14 to 22,460) and p95 latencies (0.08 to 8.24 ms) audited.
- [x] **Go / No-Go Memorandum Codified:** Formal architectural decision registered in ADR-012.
- [x] **Non-Device CDS Assertion:** Statutory non-diagnostic disclaimer maintained (`is_diagnostic: false`).
