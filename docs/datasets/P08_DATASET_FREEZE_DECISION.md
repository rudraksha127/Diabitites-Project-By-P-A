# MIND-DM: Formal Dataset Freeze Decision & Governance Protocol (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-007`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Authoritative decision document formalizing the research baseline for MIND-DM.

---

## 1. Formal Dataset Governance Taxonomy

To prevent data drift, silent schema mutations, and unreproducible experiments, MIND-DM enforces a four-state governance lifecycle for all candidate datasets:

```
DATASET LIFECYCLE STATE TRANSITIONS:
┌──────────────┐     Evidence Verified     ┌──────────────┐     Protocol Locked     ┌──────────────┐
│   PROPOSED   │ ────────────────────────> │   APPROVED   │ ──────────────────────> │    FROZEN    │
└──────────────┘                           └──────────────┘                         └──────────────┘
       │                                          │
       │ Access / DUA / CEIC Blocker             │ Missing Outcome / Data Sparsity
       ▼                                          ▼
┌────────────────────────────────────────────────────────┐
│                        BLOCKED                         │
└────────────────────────────────────────────────────────┘
```

1. **PROPOSED**: The dataset is scientifically relevant but has not undergone full local schema inspection or profiling.
2. **APPROVED**: Selection is rigorously justified by available P06/P07 evidence; dataset is cleared for selective pull or secondary evaluation.
3. **FROZEN**: The exact version, raw files, cryptographic SHA-256 fingerprints, cohort eligibility rules, time windows, and split partitions are locked. **Zero changes permitted without a formal architectural amendment**.
4. **BLOCKED**: Acquisition, ethical DUA, or outcome data availability is unresolved. **No modeling or feature engineering permitted**.

---

## 2. Formal Dataset Freeze Registry (Master Decision Table)

| Dataset Identifier | Release / Version | Cryptographic Fingerprint (SHA-256) | Research Track | Role in Project | Current Governance Status |
|---|---|---|---|---|---|
| **`SHANGHAI_T1DM`** | v1.0.0 (Figshare 38259264) | `0c1b745fb305c755c91ec8e22549d44e5be7a3dfc72bdf27a7c9339e72804b4d` | Track A (CGM) | Primary T1D Time-Series Development | **FROZEN** |
| **`SHANGHAI_T2DM`** | v1.0.0 (Figshare 38259264) | `0c1b745fb305c755c91ec8e22549d44e5be7a3dfc72bdf27a7c9339e72804b4d` | Track A (CGM) | Primary T2D Time-Series Development | **FROZEN** |
| **`UCI_130_US_HOSPITALS`** | v1.0.0 (UCI / Kaggle) | `a0928a6fcf746358c2f10b78d22deaa894458f331feea36df5ccb5f002b8bbec` | Track B (T2D) | Primary Inpatient Readmission & Titration | **FROZEN** |
| **`HUPA_UCM`** | v1.0.0 (Zenodo) | Verified Open Access Manifest | Track A (CGM) | External Independent Validation (Spain) | **APPROVED (SELECTIVE PULL)** |
| **`GLUCOSE_ML`** | v1.0.0 (GitHub / PhysioNet)| Meta-repository | Track A (CGM) | Cross-Cohort Literature Meta-Benchmark | **PROPOSED (META-BENCHMARK)** |
| **`DIATREND`** | v1.0.0 (PhysioNet) | Access Pending | Track A (CGM) | High-Density Telemetry Cohort | **BLOCKED (DUA PENDING)** |
| **`MIMIC_IV`** | v2.2 (PhysioNet) | Access Pending | Track B (T2D) | Inpatient Intensive Care & ED Cohort | **BLOCKED (DUA PENDING)** |
| **`SIDIAP`** | v2023.1 (CEIC Catalonia) | Protocol Required | Track B (T2D) | Longitudinal Outpatient Primary Care EHR | **BLOCKED (CEIC PENDING)** |
| **`DIAMOND`** | v1.0.0 (Vivli) | SAP Approval Required | Track B (T2D) | Multi-center Clinical Trial RCT Cohort | **BLOCKED (VIVLI SAP PENDING)**|

---

## 3. Specifications of Frozen Datasets

### 3.1 `SHANGHAI_T1DM`
- **Source**: Shanghai Jiao Tong University Sixth People's Hospital (Nature Sci Data 2023).
- **Population**: 12 unique patients with Type 1 Diabetes; 16 continuous telemetry series.
- **Observations**: 15,695 valid 15-minute readings (163.49 patient-days). Completeness: 100.0%.
- **Selected Variables**: Interstitial glucose (mg/dL), meal logs, subcutaneous insulin doses, CSII boluses.
- **Targets**: Continuous forecast $G(t_0 + PH)$ and binary alerts for hypoglycemia (<70), severe hypoglycemia (<54), hyperglycemia (>180), severe hyperglycemia (>250).
- **Lookback & Horizons**: Lookback $L = 24\text{ hours}$ (96 steps); Horizons $PH \in \{15, 30, 45, 60\}\text{ min}$.
- **Split Strategy**: Disjoint patient split (8 train, 2 val, 2 test).
- **License**: CC-BY-4.0.
- **Freeze Status**: **FROZEN**.

### 3.2 `SHANGHAI_T2DM`
- **Source**: Shanghai Jiao Tong University Sixth People's Hospital (Nature Sci Data 2023).
- **Population**: 105 unique patients with Type 2 Diabetes; 109 continuous telemetry series.
- **Observations**: 112,287 valid 15-minute readings (1,169.66 patient-days). Completeness: 100.0%.
- **Selected Variables**: Interstitial glucose (mg/dL), meal logs, subcutaneous insulin, baseline laboratory panels (fasting glucose, HbA1c, lipids, renal function).
- **Targets**: Continuous forecast $G(t_0 + PH)$ and acute glycemic excursion alerts.
- **Lookback & Horizons**: Lookback $L = 24\text{ hours}$ (96 steps); Horizons $PH \in \{15, 30, 45, 60\}\text{ min}$.
- **Split Strategy**: Disjoint patient split (73 train, 16 val, 16 test).
- **License**: CC-BY-4.0.
- **Freeze Status**: **FROZEN**.

### 3.3 `UCI_130_US_HOSPITALS`
- **Source**: 130 US hospitals, Health Facts database (Strack et al., BioMed Res Int 2014).
- **Population**: 71,518 unique patients; 101,766 hospital encounters (1999–2008).
- **Observations**: 99,492 analytical encounters after excluding in-hospital mortality/hospice (n=2,274).
- **Selected Variables**: Length of stay, admission type, lab test count, medication count, 23 antidiabetic drug titration statuses, primary/secondary/tertiary ICD-9 diagnoses, prior 12-month inpatient/ED/outpatient utilization.
- **Targets**: Primary: Binary acute 30-day readmission ($<30$ vs $\ge 30$); Secondary: 3-class ordinal readmission ($<30$, $>30$, $\text{NO}$).
- **Lookback & Horizons**: Inpatient admission stay (1–14 days) + prior 12-month utilization; Horizon: 30 days post-discharge.
- **Split Strategy**: Stratified 5-fold cross-validation + 20% independent holdout, grouped strictly by `patient_nbr`.
- **License**: CC-BY-4.0.
- **Freeze Status**: **FROZEN**.

---

## 4. Dataset Freeze Governance Invariant

No modification, deletion, re-downloading, or substitution of the frozen raw archives in `data/raw/` is permitted. Any future modifications to cohort eligibility, temporal lookbacks, or split protocols must be documented via a formal Architecture Decision Record (ADR) and assigned an updated freeze version (e.g. `v1.1.0`).
