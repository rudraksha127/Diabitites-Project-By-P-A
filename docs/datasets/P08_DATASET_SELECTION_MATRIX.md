# MIND-DM: Comprehensive Dataset Selection & Prioritization Matrix (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-003`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Synthesizes evaluations across P01, P04, P05, P06, and P07.

---

## 1. Multi-Criteria Evaluation Framework

Candidate datasets are evaluated against the 16 core biomedical data science principles established in Prompt 08 Section 2. Candidates are **not prioritized by raw sample size alone**; clinical suitability, outcome veracity, temporal regularity, and licensing feasibility govern all selections.

### The 16 Selection Principles
1. **Research-Question Compatibility**: Alignment with fast-scale CGM forecasting or macro-scale risk modeling.
2. **Population Compatibility**: Clear diagnosis of Type 1 or Type 2 Diabetes; clinical setting fidelity.
3. **Eligible Participants**: Sufficient unique subjects to support statistical inference.
4. **Observation Duration**: Adequate length of observation per participant.
5. **Sampling Frequency**: Temporal granularity required for the target prediction tasks.
6. **Longitudinal Coverage**: Multi-day or multi-encounter follow-up.
7. **Variable Availability**: Concordance with MIND-DM canonical schema.
8. **Medication-History Availability**: Structured tracking of insulin, oral agents, or regimen changes.
9. **Outcome-Label Availability**: Verifiable clinical ground truth (hypo/hyperglycemia or readmission).
10. **Missingness Characteristics**: Transparent generating mechanism (MCAR/MAR/MNAR).
11. **Measurement Reliability**: Sensor standard, laboratory validation, and low artefact rates.
12. **Data Quality Score**: Composite score across the 8 clinical data quality dimensions.
13. **External Validation Suitability**: Independence in geography, device, or population.
14. **Licensing & Governance**: Open access (CC-BY, ODC-By) vs restricted DUAs.
15. **Reproducibility**: Cryptographically verifiable archives and published methodology.
16. **Overlap & Leakage Risk**: Absence of duplicate patients across evaluation partitions.

---

## 2. Comprehensive Candidate Evaluation Matrix

| Evaluation Principle | Shanghai T1DM | Shanghai T2DM | UCI Diabetes 130 | HUPA-UCM | Glucose-ML | DiaTrend | MIMIC-IV | SIDIAP | DIAMOND Trial |
|---|---|---|---|---|---|---|---|---|---|
| **1. RQ Compatibility** | **High** (CGM) | **High** (CGM) | **High** (Inpatient) | **High** (CGM) | **Moderate** (Mixed) | **High** (CGM) | **Moderate** (ICU) | **High** (EHR) | **High** (RCT) |
| **2. Population Type** | T1D Adult (China) | T2D Adult (China) | T2D Adult (USA) | T1D Adult (Spain) | Heterogeneous | T1D/T2D (USA) | ICU Inpatient | T2D Primary Care | T1D/T2D Adults |
| **3. Participants (N)** | 12 (16 series) | 105 (109 series)| 71,518 unique pts | 12 outpatients | ~150 pooled | ~54 patients | ~50,000 ICU pts | ~300,000 pts | 158 RCT pts |
| **4. Duration** | 10.2 days/pt | 10.7 days/pt | 1–14 days/stay | 14 days/pt | Highly variable | Up to 180 days | Days to weeks | Up to 15 years | 24 weeks |
| **5. Sampling Freq** | 15-min regular | 15-min regular | Per admission | 5-min regular | 5m, 15m mixed | 5-min regular | Irregular | 3–6 months | 5-min CGM |
| **6. Longitudinal Cov**| 163.5 pt-days | 1,169.7 pt-days| 10-year EHR | 168 pt-days | Variable | Multi-month | Multi-admission| Multi-year | 6 months |
| **7. Variable Mapping**| Glucose, meals, insulin | Glucose, meals, meds | 50 clinical cols | Glucose, bolus, basal| Varies by subset | Glucose, events | Labs, vitals, meds| Diagnoses, labs, meds| CGM, labs, visits |
| **8. Medication Data** | Units & MDI/CSII | Prescribed agents | Inpatient titration | Basal & Bolus | Partial | Timestamped logs | EMAR bedside | Dispensing & claims | Protocolized dosing |
| **9. Outcome Labels** | Hypo/Hyper events | Hypo/Hyper events| 30d readmission | Hypo/Hyper events | Hypo/Hyper | Hypo/Hyper | Mortality, LOS | Complications, labs| Baseline vs 24w |
| **10. Missingness** | 0.0% CGM drop | 0.0% CGM drop | 45/50 cols complete| <5% dropout | High variation | Low dropout | High sparsity | Missing at random | Very low dropout |
| **11. Reliability** | FreeStyle Libre | FreeStyle Libre | Standard hospital | Medtronic/Dexcom | Mixed sensors | Dexcom G6 | Hospital instruments| Certified labs | Certified labs |
| **12. Quality Score** | **9.2 / 10** | **9.2 / 10** | **8.8 / 10** | **8.7 / 10** | **6.5 / 10** | **8.9 / 10** | **8.5 / 10** | **9.1 / 10** | **9.4 / 10** |
| **13. Ext Validation** | Primary Dev | Primary Dev | Primary Dev | **Ideal Ext Test** | Meta-benchmark | Ext Candidate | Secondary Hosp | Chronic Target | Trial Target |
| **14. Licensing** | CC-BY-4.0 | CC-BY-4.0 | CC-BY-4.0 | CC-BY-4.0 (Zenodo)| Mixed Open | PhysioNet DUA | PhysioNet DUA | CEIC Protocol | Vivli SAP Review |
| **15. Reproducibility** | Full SHA-256 | Full SHA-256 | Full SHA-256 | Verifiable | Complex meta | Restricted | Restricted | Non-distributable| Restricted |
| **16. Overlap Risk** | None with T2D | None with T1D | None with Track A| Disjoint Spanish | Overlaps Shanghai| Unknown | Disjoint | Disjoint | Disjoint |
| **FINAL STATUS** | **FROZEN** | **FROZEN** | **FROZEN** | **APPROVED_PULL**| **PROPOSED_META** | **BLOCKED** | **BLOCKED** | **BLOCKED** | **BLOCKED** |

---

## 3. Task-Specific Selection Decisions & Rationale

### 3.1 Track A: CGM Time-Series Intelligence

```
Track A Workflow Selection:
[ ShanghaiT1DM (Frozen) ] ──> Primary T1D Model ────┐
[ ShanghaiT2DM (Frozen) ] ──> Primary T2D Model ────┼──> Out-of-Distribution Validation ──> [ HUPA-UCM (Approved) ]
[ Glucose-ML (Proposed) ] ──> Meta-Benchmark Audit  ┘
[ DiaTrend (Blocked)    ] ──> Suspended Pending PhysioNet DUA
```

1. **Primary Forecasting Datasets**: **`ShanghaiT1DM`** and **`ShanghaiT2DM`**.
   - *Evidence*: 100% complete CGM streams; 99.99% adherence to 15-minute grid; verified SHA-256 checksums; open CC-BY-4.0 licensing; concurrent meal and insulin injection logs.
   - *Status*: **FROZEN**.
2. **Secondary External Validation Dataset**: **`HUPA-UCM`**.
   - *Evidence*: Completely independent European cohort (Madrid, Spain); different sensor hardware (Medtronic Enlite / Dexcom G4); 5-minute native resolution; open access on Zenodo.
   - *Status*: **APPROVED FOR SELECTIVE PULL**.
3. **Controlled Missingness & Sensor Noise Benchmark**: **`ShanghaiT1DM / T2DM`**.
   - *Evidence*: 100% complete baseline telemetry allows synthetic generation of controlled block gaps (1h, 2h, 4h), random dropouts (MCAR/MAR/MNAR), and additive sensor noise with exact mathematical ground truth.

### 3.2 Track B: Longitudinal Inpatient Risk Intelligence

1. **Primary Inpatient Risk Cohort**: **`UCI 130-US Hospitals`**.
   - *Evidence*: 101,766 hospitalizations across 71,518 unique patients from 130 US hospitals; complete 30-day readmission ground truth; 23 tracked antidiabetic medications; open CC-BY-4.0 licensing.
   - *Status*: **FROZEN**.
2. **Blocked Outpatient Chronic Trajectory Cohorts**:
   - **`SIDIAP`**: Required for 5-year microvascular complication incidence (retinopathy, nephropathy) and continuous HbA1c deterioration. **BLOCKED** pending CEIC ethical protocol in Catalonia.
   - **`MIMIC-IV`**: Supplementary inpatient ICU/ED cohort. **BLOCKED** pending PhysioNet credentialed DUA.
   - **`DIAMOND`**: High-grade clinical trial cohort. **BLOCKED** pending Vivli Independent Review Panel approval.

---

## 4. Decision Log Summary

- **DEC-08-01**: Formally freeze `ShanghaiT1DM` and `ShanghaiT2DM` as the authoritative primary development cohorts for Track A.
- **DEC-08-02**: Formally freeze `UCI_130_US_HOSPITALS` as the primary inpatient risk development cohort for Track B.
- **DEC-08-03**: Approve `HUPA_UCM` for selective external validation pull during cross-cohort generalizability testing.
- **DEC-08-04**: Formally block outpatient complication incidence and continuous outpatient HbA1c deterioration modeling, documenting that UCI 130 cannot support these non-inpatient tasks.
