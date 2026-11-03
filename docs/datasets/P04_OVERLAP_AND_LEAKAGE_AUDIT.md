# MIND-DM: Dataset Overlap, Shared Cohorts & Data Leakage Audit
## Document ID: `P04_OVERLAP_AND_LEAKAGE_AUDIT.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 04 of 54 — Dataset Discovery, Deep Research & Verification  
**Document Version:** 1.0.0  
**Status:** Approved Dataset Audit & Evidence Registry  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P03_DATA_SPLITTING_POLICY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATA_SPLITTING_POLICY.md) | [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md)  
**Companion Documents:** [P04_DATASET_LITERATURE_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_LITERATURE_MATRIX.md) | [P04_VARIABLE_AVAILABILITY_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_VARIABLE_AVAILABILITY_MATRIX.md) | [P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md) | [P04_DATASET_COMPATIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_COMPATIBILITY.md) | [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md) | [P04_DATASET_SELECTION_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_SELECTION_DECISION.md)

---

## 1. The Risk of Hidden Overlap in Diabetes ML

In continuous glucose monitoring research, aggregated multi-dataset benchmark frameworks (such as Glucose-ML) routinely bundle prominent standalone open-access datasets. If an investigator trains a machine learning architecture on an aggregate collection and subsequently evaluates it on an ostensibly "external" standalone dataset that was already embedded within the aggregate, **catastrophic 100% data leakage occurs**, rendering reported benchmark superiority fraudulent.

MIND-DM executes an explicit, evidence-based overlap audit across all candidate data sources.

---

## 2. Identified Cohort Overlaps & Parent-Child Relationships

```
+----------------------------------------------------------------------------------------------------+
|                                    COHORT OVERLAP TAXONOMY                                         |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  PARENT AGGREGATION: GLUCOSE-ML COLLECTION                                                        |
|  * Bundles: ShanghaiT1DM (12 pts), ShanghaiT2DM (105 pts), DiaTrend (54 pts), OhioT1DM (12 pts)    |
|  * Bundles: D1NAMO (29 pts), Hall et al. 2018 (57 pts), Broll (20 pts), Dubosson (9 pts)          |
|                                                                                                    |
|  CRITICAL ANTI-PATTERN: DO NOT TRAIN ON GLUCOSE-ML AND TEST ON SHANGHAI OR DIATREND.               |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

### 2.1 Glucose-ML vs. Standalone Track A Cohorts
- **Overlap Status:** **CONFIRMED DIRECT OVERLAP**.
- **Evidence:** The Glucose-ML project explicitly incorporates the raw CSV streams from `ShanghaiT1DM` ($N=12$), `ShanghaiT2DM` ($N=105$), and `DiaTrend` ($N=54$) in its standard preprocessing manifest.
- **Leakage Prevention Rule:** If the Glucose-ML collection is used for pre-training or multi-cohort benchmarking, `ShanghaiT1DM`, `ShanghaiT2DM`, and `DiaTrend` **must be completely excluded from the training split** if they are designated as holdout test benchmarks.

### 2.2 ShanghaiT1DM vs. ShanghaiT2DM
- **Overlap Status:** **NO OVERLAP (VERIFIED MUTUALLY EXCLUSIVE)**.
- **Evidence:** Foundational publications (Wang et al., *Sci Data* 2023) confirm that ShanghaiT1DM ($N=12$) and ShanghaiT2DM ($N=105$) represent distinct patient cohorts enrolled under different clinical criteria at SJTU Sixth People's Hospital.
  - T1DM patient identifiers: `Patient_01` through `Patient_12`.
  - T2DM patient identifiers: `Patient_1001` through `Patient_1105`.
- **Methodological Role:** These two datasets provide an ideal, scientifically pure scenario for evaluating **cross-phenotype domain transfer** (training on T2D and testing zero-shot generalization on T1D, and vice versa).

### 2.3 UCI Diabetes 130-US Hospitals (Multiple Encounters per Patient)
- **Overlap Status:** **INTERNAL MULTI-ENCOUNTER OVERLAP**.
- **Evidence:** The dataset contains 101,766 hospital admission records, but represents only 71,518 unique diabetic individuals. Approximately 20,000 patients have between 2 and 40 repeat hospital readmissions.
- **Leakage Prevention Rule:**
  - Splitting must strictly group by the unique patient identifier (`patient_nbr`), **never** by the encounter identifier (`encounter_id`).
  - Splitting by `encounter_id` leaks identical patient comorbidity baselines and demographic profiles across train and test partitions.

### 2.4 MIMIC-IV Clinical Database (Repeat ICU Stays)
- **Overlap Status:** **INTERNAL MULTI-ADMISSION OVERLAP**.
- **Evidence:** A single individual (`subject_id`) frequently has multiple hospital admissions (`hadm_id`) and multiple ICU stays (`stay_id`) over time.
- **Leakage Prevention Rule:** All splits must partition strictly by `subject_id`. All ICU stays, ED visits, and bedside glucose observations for a subject must reside in the same partition.

---

## 3. Protocol for Leakage Prevention in Downstream Prompts

To guarantee zero leakage during Prompt 05 acquisition and subsequent model development:
1. **Pre-Split Cryptographic Fingerprinting:** Prior to model training, the Data Engineering layer will hash all subject identifiers and assert that $\text{Train}_{\text{IDs}} \cap \text{Val}_{\text{IDs}} \cap \text{Test}_{\text{IDs}} = \emptyset$.
2. **Explicit Cross-Cohort Exclusions:** Any run trained on a merged multi-source repository must log an explicit exclusion list of all individual patient IDs participating in external validation benchmarks.
