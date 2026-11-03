# MIND-DM: External Validation & Generalizability Protocol (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-006`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Subject:** External Validation Strategy, Domain Shift Auditing, Hardware Transportability & Leakage Prevention  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Implements validation frameworks from [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) and [P07_POPULATION_HETEROGENEITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_POPULATION_HETEROGENEITY.md).

---

## 1. Principles of External Clinical Validation

In healthcare artificial intelligence, internal cross-validation evaluates whether a model has memorized the statistical patterns of a single hospital or sensor system. **External validation** is the mandatory gate that determines whether an algorithm can generalize across:
1. **Geographic & Demographic Shifts**: Different patient ethnicities, dietary compositions, and lifestyle routines.
2. **Device & Sensor Shifts**: Variations in electrochemical sensor kinetics, enzymatic degradation, factory vs fingerstick calibration, and sampling intervals.
3. **Practice Pattern Shifts**: Heterogeneity in local clinical protocols, medication formularies, and admission thresholds.

```
MIND-DM VALIDATION HIERARCHY:
┌─────────────────────────────────────────────────────────────────────────┐
│ LEVEL 1: INTERNAL VALIDATION                                            │
│ K-Fold Cross-Validation on Development Cohort (Shanghai / UCI 130)      │
├─────────────────────────────────────────────────────────────────────────┤
│ LEVEL 2: DISJOINT INTERNAL HOLDOUT TEST                                 │
│ Held-out Patients (15–20%) never seen during model training/tuning      │
├─────────────────────────────────────────────────────────────────────────┤
│ LEVEL 3: EXTERNAL OUT-OF-DISTRIBUTION VALIDATION                        │
│ Independent Institution, Country, Device, and Healthcare System         │
│ (e.g. HUPA-UCM for Track A; Future MIMIC-IV / SIDIAP for Track B)       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Dataset Overlap & Independence Audit

Before assigning any external validation dataset, a comprehensive provenance and identity audit was performed to eliminate latent data contamination:

| Dataset Comparison | Potential Overlap Domain | Verified Audit Evidence | Contamination Risk | Validation Status |
|---|---|---|---|---|
| **Shanghai T1DM vs Shanghai T2DM** | Shared participants or hospital stays | Disjoint participant identifiers (`1001`–`1012` for T1D; `2001`–`2105` for T2D); separate clinical admissions. | **Zero Overlap (0.0%)** | Valid Disjoint Cohorts |
| **Shanghai CGM vs HUPA-UCM** | Shared investigators, clinics, or subjects | Shanghai: Shanghai Sixth People's Hospital (China, 2020–2021).<br>HUPA-UCM: Hospital Puerta de Hierro (Spain, 2018–2019). | **Zero Overlap (0.0%)** | **TRUE INDEPENDENT EXTERNAL VALIDATION** |
| **Shanghai CGM vs Glucose-ML** | Shared public repository subsets | **Glucose-ML explicitly incorporates ShanghaiT1DM and ShanghaiT2DM** as constituent sub-corpora. | **HIGH CONTAMINATION RISK** | **CANNOT USE GLUCOSE-ML AS EXTERNAL BENCHMARK FOR SHANGHAI MODELS** |
| **UCI 130 vs Track A CGM** | Any patient or institution overlap | UCI 130: US hospitals (1999–2008).<br>Shanghai: Chinese tertiary center (2020–2021). | **Zero Overlap (0.0%)** | Completely Disjoint Domains |

*Critical Scientific Invariant*: Because `Glucose-ML` includes Shanghai data, evaluating a Shanghai-trained model on Glucose-ML would induce cross-dataset leakage. `Glucose-ML` is restricted to meta-benchmark reference only.

---

## 3. Track A External Validation Protocol (`HUPA-UCM`)

### 3.1 Target Validation Cohort Overview
- **Dataset**: `HUPA-UCM` (Universidad Complutense de Madrid / Hospital Puerta de Hierro, Spain).
- **Population**: 12 adult outpatients with Type 1 Diabetes Mellitus.
- **Access Status**: Open Access via Zenodo (CC-BY-4.0); **APPROVED FOR SELECTIVE PULL**.

### 3.2 Controlled Distribution Shift Dimensions

```
Domain Shift Stress Test:
┌─────────────────────────┬─────────────────────────┬─────────────────────────┐
│ DOMAIN DIMENSION        │ TRAINING (Shanghai T1D) │ EXTERNAL TEST (HUPA-UCM)│
├─────────────────────────┼─────────────────────────┼─────────────────────────┤
│ Geography & Ancestry    │ Shanghai, China (Asian) │ Madrid, Spain (Caucas.) │
│ Dietary Carbohydrates   │ High Glycemic (Rice)    │ Mediterranean Diet      │
│ Sensor Hardware         │ Abbott FreeStyle Libre  │ Medtronic Enlite/Dexcom │
│ Measurement Frequency   │ 15-Minute Nominal       │ 5-Minute Continuous     │
│ Clinical Setting        │ Monitored In/Outpatient │ Free-living Outpatient  │
└─────────────────────────┴─────────────────────────┴─────────────────────────┘
```

### 3.3 Technical Harmonization Pipeline for HUPA-UCM
To test the Shanghai-trained model on HUPA-UCM without corrupting the experimental freeze:
1. **Temporal Subsampling**: The 5-minute continuous series of HUPA-UCM will be downsampled to a 15-minute grid (taking every 3rd observation) to match the input feature space of the frozen Shanghai model.
2. **Zero Fine-Tuning Mandate**: The model will be evaluated **strictly zero-shot (out-of-the-box)** on HUPA-UCM to assess raw transferability.
3. **Transportability Degradation Index ($\Delta_{\text{trans}}$)**:
   $$\Delta_{\text{trans}} = \frac{\text{RMSE}_{\text{HUPA}} - \text{RMSE}_{\text{Shanghai\_Test}}}{\text{RMSE}_{\text{Shanghai\_Test}}} \times 100\%$$
   A $\Delta_{\text{trans}} \le 20.0\%$ indicates acceptable device and geographic transportability.

---

## 4. Track B External Validation Landscape

### 4.1 Internal Disjoint Holdout (Level 2)
For the frozen `UCI_130_US_HOSPITALS` dataset:
- **Partitioning**: 20% of unique patients (~14,300 patients, ~20,350 encounters) are permanently held out in an independent evaluation partition.
- **Grouping**: Strict `GroupKFold` partitioning ensures that zero patients appear in both training and test partitions.

### 4.2 External Hospital Validation (Level 3 - Blocked Candidates)
- **Candidate 1: `MIMIC-IV-ED`**:
  - Provides independent US hospital validation for inpatient glycemic instability and readmission.
  - *Current Status*: **BLOCKED** pending PhysioNet credentialed DUA approval.
- **Candidate 2: `SIDIAP`**:
  - Provides European primary care EHR external validation for chronic complication risk.
  - *Current Status*: **BLOCKED** pending institutional CEIC ethical review in Catalonia.

---

## 5. Summary of Validation Invariants

- **No Data Leakage**: Disjoint patient partitioning is strictly enforced across all tracks.
- **No Reverse Generalization Claims**: T1D models must never be evaluated solely on T2D data and claimed as generalizable diabetes solutions.
- **Pre-Registration of Evaluation Scripts**: Validation scripts will be locked prior to test set inference to prevent metric post-selection or test set overfitting.
