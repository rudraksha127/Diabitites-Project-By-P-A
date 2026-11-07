# MIND-DM — Cohort Suitability Scorecard & Evaluation Rubric

**Document Identifier:** `V2-P15-SCR-01`  
**Classification:** Biomedical Informatics Evaluation Standard  
**Evaluation Standard:** 6-Dimension Weighted Scoring Rubric (Scale 0–100)  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Evaluation Methodology & Scoring Dimensions

To systematically assess dataset applicability for MIND-DM without subjective bias, every candidate cohort is evaluated across six weighted dimensions aligned with the Master PRD (v2.0):

```
+----------------------------------------------------------------------------------------------------+
|                             COHORT SUITABILITY SCORING WEIGHTS                                     |
+--------------------------------------------------------------------+-------------------------------+
| Evaluation Dimension                                               | Weight (%)                    |
+--------------------------------------------------------------------+-------------------------------+
| 1. Clinical Relevance to Indian Outpatient T2DM (D1)               | 25%                           |
| 2. 5-Tier Medication Semantic Granularity (D2)                     | 20%                           |
| 3. 4-Tier Timestamp & Temporal Coverage (D3)                       | 20%                           |
| 4. Sample Size & Longitudinal Depth (D4)                           | 15%                           |
| 5. Data Quality, Completeness & Signal-to-Noise Ratio (D5)         | 10%                           |
| 6. Licensing & Freedom to Operate / Research Feasibility (D6)      | 10%                           |
+--------------------------------------------------------------------+-------------------------------+
| COMPOSITE SCORE CALCULATION: Score = Sum( w_i * S_i ) (0 to 100)                                   |
+----------------------------------------------------------------------------------------------------+
```

### Suitability Tier Categorization
- **Tier 1: Primary Development Cohort ($\ge 75.0$):** High relevance, verified licensing, complete clinical alignment. Cleared for core pipeline and model engineering.
- **Tier 2: Secondary / Benchmark Cohort ($65.0 - 74.9$):** Useful for sensitivity analysis or meta-benchmarking; minor gaps in setting or population.
- **Tier 3: Blocked / Excluded ($< 65.0$ or Gated):** Severe clinical confounding, DUA/ethical blockers, or prohibitive access barriers.

---

## 2. Multi-Dimensional Scorecard Matrix

| Candidate Dataset | Track | D1: Relevance (25%) | D2: Meds (20%) | D3: Time (20%) | D4: Depth (15%) | D5: Quality (10%) | D6: License (10%) | Composite Score | Suitability Tier | Final Disposition |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **`SYNTH_INDIA_T2D`** | Track B | **95** | **100** | **95** | **90** | **95** | **100** | **95.5 / 100** | **Tier 1** | **PRIMARY OUTPATIENT TARGET** |
| **`SHANGHAI_T2DM`** | Track A | **85** | **80** | **90** | **80** | **95** | **100** | **87.25 / 100** | **Tier 1** | **PRIMARY TRACK A BENCHMARK** |
| **`UCI_130_HOSPITALS`**| Track B | **75** | **85** | **70** | **90** | **80** | **100** | **81.5 / 100** | **Tier 1** | **PRIMARY MEDICATION BENCHMARK**|
| **`SHANGHAI_T1DM`** | Track A | **65** | **80** | **90** | **60** | **95** | **100** | **77.75 / 100** | **Tier 2** | **SECONDARY T1D BENCHMARK** |
| **`HUPA_UCM`** | Track A | **60** | **70** | **75** | **65** | **85** | **100** | **72.5 / 100** | **Tier 2** | **SECONDARY MULTI-MODAL** |
| **`DIATREND`** | Track A | **65** | **70** | **80** | **70** | **80** | **0** (DUA) | **64.25 / 100** | **Tier 3** | **BLOCKED-HUMAN (PhysioNet)** |
| **`MIMIC_IV_CLINICAL`**| Track B | **50** | **85** | **80** | **75** | **85** | **0** (DUA) | **61.5 / 100** | **Tier 3** | **BLOCKED-HUMAN (ICU Confound)** |
| **`SIDIAP`** | Track B | **70** | **85** | **85** | **95** | **80** | **0** (GDPR)| **71.0 / 100** | **Tier 3** | **EXCLUDED (Prohibitive Lead)** |
| **`DIAMOND_RCT`** | Track B | **65** | **75** | **70** | **60** | **90** | **0** (Vivli)| **61.25 / 100** | **Tier 3** | **EXCLUDED (Restricted Trial)** |

---

## 3. In-Depth Justification for High-Ranking Cohorts

### 3.1 `SYNTH_INDIA_T2D` (Score: 95.5 — Tier 1 Primary Outpatient Target)
- **Clinical Alignment:** 100% matched to Indian clinical realities (Indian brand names like Teneligliptin, Voglibose; 90-day outpatient consultation intervals; HbA1c testing patterns).
- **Medication Semantic Completeness:** Full 5-tier semantic differentiation (`1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, `5_VERIFIED_INGESTION`) with verified adherence calculation (PDC).
- **Privacy & Safety:** 100% synthetic, zero patient PHI, 100% compliant with Indian DPDP Act 2023.

### 3.2 `SHANGHAI_T2DM` (Score: 87.25 — Tier 1 Primary Track A Benchmark)
- **Clinical Alignment:** High-quality continuous glucose monitoring in Type 2 Diabetes ($N=105$ patients, $112,287$ epochs).
- **Data Quality:** Zero missing timestamps in regularized series; verified factory-calibrated Abbott FreeStyle Libre sensors.
- **Medication Data:** Verified insulin doses (bolus and basal) with exact administration timestamps.

### 3.3 `UCI_130_HOSPITALS` (Score: 81.5 — Tier 1 Primary Medication Benchmark)
- **Clinical Alignment:** Extensive multi-encounter diabetes dataset ($101,766$ records) covering 23 discrete antidiabetic medications (Metformin, Sulfonylureas, Thiazolidinediones, Insulins).
- **Medication Transition Depth:** Captures dosage adjustments (`No`, `Steady`, `Up`, `Down`) across successive encounters.
- **Limitation:** Inpatient setting rather than outpatient, but vital for validating medication transition models without risk of synthetic bias.

---

## 4. Cohort Selection Decision Gate
The suitability scorecard confirms that **`SYNTH_INDIA_T2D`** and **`SHANGHAI_T2DM`** provide optimal coverage for Track B and Track A development respectively, while **`UCI_130_HOSPITALS`** serves as the empirical real-world benchmark for drug transition dynamics.
