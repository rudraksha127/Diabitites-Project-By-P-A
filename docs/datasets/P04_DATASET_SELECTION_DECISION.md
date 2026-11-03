# MIND-DM: Final Dataset Selection Decision & Acquisition Roadmap
## Document ID: `P04_DATASET_SELECTION_DECISION.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 04 of 54 — Dataset Discovery, Deep Research & Verification  
**Document Version:** 1.0.0  
**Status:** Approved Dataset Audit & Evidence Registry  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md)  
**Companion Documents:** [P04_DATASET_LITERATURE_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_LITERATURE_MATRIX.md) | [P04_VARIABLE_AVAILABILITY_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_VARIABLE_AVAILABILITY_MATRIX.md) | [P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md) | [P04_DATASET_COMPATIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_COMPATIBILITY.md) | [P04_OVERLAP_AND_LEAKAGE_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_OVERLAP_AND_LEAKAGE_AUDIT.md) | [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md)

---

## 1. Executive Selection Summary

Based on rigorous biomedical auditing, legal licensing review, variable availability mapping, and clinical feasibility assessments, the MIND-DM research programme establishes the definitive candidate selection for Track A and Track B development.

```
+----------------------------------------------------------------------------------------------------+
|                                    FINAL DATASET SELECTION MATRIX                                  |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  TRACK A: CGM TIME-SERIES INTELLIGENCE                                                             |
|  * Primary Core Benchmark:       ShanghaiT2DM (N=105, 5-min FreeStyle Libre, Meals, OADs, Insulin)  |
|  * Primary Multimodal Benchmark: HUPA-UCM (N=25, 5-min Libre 2, Synchronized Fitbit Telemetry)     |
|  * Secondary / Transfer Benchmark: ShanghaiT1DM (N=12, T1D Cross-Population Transfer)             |
|  * Advanced Noise Benchmark:     DiaTrend (N=54, Dexcom G6 + Empatica E4 Wristband) [Tier C]      |
|                                                                                                    |
|  TRACK B: LONGITUDINAL T2D INTELLIGENCE                                                            |
|  * Primary Inpatient Benchmark:  UCI Diabetes 130-US Hospitals (N=71,518 pts, 23 Med Changes)     |
|  * Target Outpatient Gold-Std:   SIDIAP Primary Care Cohort (N=400,000+ T2D trajectories) [Tier D] |
|  * Bridging Multi-Scale Target:  DIAMOND Clinical Trial (N=384, Serial HbA1c + 5-min CGM) [Tier D] |
|  * Acute Inpatient Telemetry:    MIMIC-IV (N=50,000+ ICU diabetic admissions, eMAR) [Tier C]       |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Selection Rationale by Domain

### 2.1 Track A: Primary Core Candidates
1. **ShanghaiT2DM ($N=105$):**  
   *Justification:* Provides the largest open-access ($N=105$), high-frequency (5-minute) ambulatory CGM cohort specifically focusing on **Type 2 Diabetes**. Contains documented oral antidiabetic medications (Metformin, Sulfonylureas, SGLT2i), meal carbohydrate logs, and laboratory baselines under an unrestricted CC BY 4.0 license. Designated as the primary training and cross-validation benchmark for Task A (Forecasting) and Task B (Acute Event Classification).
2. **HUPA-UCM ($N=25$):**  
   *Justification:* Free-living real-world T1D monitoring combining modern Abbott FreeStyle Libre 2 with synchronized consumer smartwatch actigraphy (Fitbit Ionic). Enables research on irregular-time representations (RQ1), activity-augmented glucose dynamics, and multimodal forecasting.
3. **ShanghaiT1DM ($N=12$):**  
   *Justification:* Same hospital, identical clinical protocol, and identical sensor hardware as ShanghaiT2DM, but enrolled exclusively in Type 1 Diabetes. Serves as the designated gold standard for **cross-population zero-shot transferability** (testing how well a model trained on T2D generalizes to T1D physiology without retuning).
4. **DiaTrend ($N=54$):**  
   *Justification:* Over 27,000 days of ambulatory Dexcom G6 data paired with medical-grade Empatica E4 physiological telemetry. Designated for specialized research into **nocturnal compression artefact (PISA) discrimination** (RQ2) and long-duration missingness analysis.

### 2.2 Track B: Primary & Target Candidates
1. **UCI Diabetes 130-US Hospitals ($N=71,518$ unique patients, 101,766 encounters):**  
   *Justification:* Immediate open-access (CC BY 4.0) clinical database covering 10 years of acute diabetes admissions across 130 hospitals. Features explicit tracking of 23 antidiabetic medications with dosage change directions (`Up`, `Down`, `Steady`, `No`) and 30-day hospital readmission endpoints. Designated as the primary baseline for inpatient medication-change modeling.
2. **SIDIAP (Catalan Primary Care Longitudinal Cohort):**  
   *Justification:* The definitive real-world population registry for chronic outpatient T2D trajectory modeling. Features over 400,000 longitudinal patient histories with serial certified laboratory $\text{HbA}_{1c}$, complete retail pharmacy dispensation (ATC codes), and linked micro/macrovascular complication outcomes (DKD, DR, MACE). Remains the primary target for Task C (Longitudinal Deterioration) and Task D (Complication Survival Models).
3. **DIAMOND Trial ($N=384$):**  
   *Justification:* Bridges acute CGM dynamics with 6-month clinical trial $\text{HbA}_{1c}$ outcomes under regulated clinical oversight. Serves as the target dataset for late-stage hierarchical multi-scale fusion.

---

## 3. Explicit Exclusion of Unsuitable Datasets by Task

To preserve scientific validity, the following datasets are formally marked as **UNSUITABLE** for specific tasks:
- **UCI 130-US Hospitals & MIMIC-IV are UNSUITABLE for Task A (CGM Forecasting):** They contain no continuous 5-minute CGM telemetry. Any attempt to evaluate continuous forecasting on discrete inpatient encounters is a methodological error.
- **ShanghaiT1DM, ShanghaiT2DM, and HUPA-UCM are UNSUITABLE for Task C & Task D (Multi-Year Complication Risk):** Maximum observation duration is 14 days per patient; they cannot evaluate 6-month $\text{HbA}_{1c}$ deterioration or 3-year microvascular damage.
- **MIMIC-IV is UNSUITABLE for Outpatient T2D Management:** ICU glucose instability is driven by acute sepsis, surgical stress, and intravenous inotropes, not chronic outpatient disease progression.

---

## 4. Proposed Dataset Acquisition Sequence for Prompt 05

The acquisition pipeline for Prompt 05 is strictly ordered by legal accessibility and immediate research readiness:

```mermaid
flowchart TD
    P05["Prompt 05: Data Ingestion & Provenance Initiation"]
    
    subgraph Phase1["Phase 1: Tier A Immediate Ingestion (Open Access)"]
        A1["ShanghaiT2DM (Primary Track A)"]
        A2["ShanghaiT1DM (Transfer Benchmark)"]
        A3["HUPA-UCM (Multimodal Benchmark)"]
        A4["UCI 130-US Hospitals (Track B Baseline)"]
    end
    
    subgraph Phase2["Phase 2: Tier C Credentialed Ingestion (PhysioNet DUA)"]
        C1["DiaTrend (Sensor Artefacts & Wearables)"]
        C2["MIMIC-IV (Inpatient Acute Instability)"]
    end
    
    subgraph Phase3["Phase 3: Tier D Institutional Preparation (Protocol Gated)"]
        D1["DIAMOND (Vivli SAP Submission)"]
        D2["SIDIAP (OMOP CDM Schema Mapping & Protocol)"]
    end
    
    P05 --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
```
