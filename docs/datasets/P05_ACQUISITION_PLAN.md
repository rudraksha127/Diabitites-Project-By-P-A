# MIND-DM: Dataset Acquisition Plan & Protocol Architecture
## Document ID: `P05_ACQUISITION_PLAN.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 05 of 54 — Dataset Acquisition & Integrity Verification  
**Document Version:** 1.0.0  
**Status:** Approved Research Protocol  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P04_DATASET_SELECTION_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_SELECTION_DECISION.md)  
**Registry Reference:** [dataset_registry.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/dataset_registry.yaml) | [acquisition_manifest.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/acquisition_manifest.yaml)

---

## 1. Executive Protocol Overview

The MIND-DM dataset acquisition plan formalizes the systematic, legal, reproducible, and verifiable ingestion of clinical diabetes datasets. In strict compliance with Prompt 04 audits ([P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md)) and clinical research governance ([P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md)), data acquisition is executed under a tripartite tiering structure:

```mermaid
flowchart TD
    subgraph CAT_A["Category A: Public Immediate Acquisition (Open Access)"]
        A1["ShanghaiT1DM & ShanghaiT2DM (Figshare Article 20444397)"]
        A2["UCI Diabetes 130-US Hospitals (UCI ML Repository #296)"]
        A3["HUPA-UCM (Mendeley Data DOI 10.17632/3hbcscwz44.1)"]
        A4["Glucose-ML Subsets (Open Repositories)"]
    end

    subgraph CAT_B["Category B: Credential-Gated Ingestion (PhysioNet DUA)"]
        B1["DiaTrend (PhysioNet v1.0.0, N=54, CITI + PhysioNet DUA)"]
        B2["MIMIC-IV (PhysioNet v2.2, N=50k+ Inpatients, CITI Gated)"]
    end

    subgraph CAT_C["Category C: Institutional Access (Ethics & Scientific Committee)"]
        C1["SIDIAP (IDIAPJGol Catalonia Registry, N=400k+ T2D, IRB + CEIC)"]
        C2["DIAMOND (Vivli Trial Archive, N=158 MDI, SAP + Data Use Agreement)"]
    end

    CAT_A -->|"Automated Streaming Download + Checksum Verification"| RAW_STORE["Local Immutable Raw Storage: data/raw/"]
    CAT_B -->|"Access Blocker Logged + Credentialing Requirements"| BLOCKER_DOC["docs/datasets/P05_ACCESS_BLOCKERS.md"]
    CAT_C -->|"Institutional Governance Pathway Formalized"| BLOCKER_DOC
```

---

## 2. Dataset Ingestion Tiers & Legal Authorization

### 2.1 Category A: Public Open-Access Datasets
Category A datasets possess unambiguous, open-access research licensing requiring neither credentialed individual authorization nor committee review.

| Dataset ID | Research Track | Primary License | Verified Direct Source Endpoint | Ingestion Mode |
| :--- | :--- | :--- | :--- | :--- |
| `SHANGHAI_T1DM` & `SHANGHAI_T2DM` | Track A (CGM) | Creative Commons Attribution 4.0 (CC BY 4.0) | `https://ndownloader.figshare.com/files/38259264` | Streaming HTTP, SHA-256 verification, safe ZIP extraction |
| `UCI_130_US_HOSPITALS` | Supplementary Clinical / Track B Baseline | Creative Commons Attribution 4.0 (CC BY 4.0) | `https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip` | Streaming HTTP, SHA-256 verification, safe ZIP extraction |
| `HUPA_UCM` | Track A (Multimodal) | Creative Commons Attribution 4.0 (CC BY 4.0) | `https://data.mendeley.com/public-api/datasets/3hbcscwz44` | Selective API acquisition per multimodal cohort demand |
| `GLUCOSE_ML` | Track A (Benchmark) | Harmonized Open Access / Code MIT | `https://github.com/Augmented-Health-Lab/Glucose-ML-Project` | Selective constituent sub-cohort pull |

### 2.2 Category B: Credential-Gated Datasets
Access strictly requires verified biomedical researcher status through PhysioNet and human research subject protection ethics certification:
- **`DIATREND`:** PhysioNet Credentialed Health Data License. Requires CITI "Data or Specimens Only Research" certification, institutional identity verification, and countersigned Data Use Agreement (DUA).
- **`MIMIC_IV`:** PhysioNet Credentialed Health Data License v1.5.0. Strict prohibition against data re-identification, third-party distribution, or automated crawling without individual researcher credentialing.

### 2.3 Category C: Institutionally Governed Cohorts
Access requires formal external institutional and ethics committee approval:
- **`SIDIAP`:** Primary Care Clinical Informatics System of Catalonia. Requires research protocol submission to IDIAP Jordi Gol Ethical Committee of Clinical Research (CEIC), followed by scientific committee approval and data transfer agreement.
- **`DIAMOND`:** Randomized Clinical Trial. Requires Statistical Analysis Plan (SAP) submission to Vivli Independent Review Panel, formal institutional contracting, and execution in secure analytical environments.

---

## 3. Storage Hierarchy & Immutability Architecture

All raw acquired data is isolated in dedicated subdirectories under `data/raw/` and guarded by strict access controls and filesystem permissions:

```
data/
├── raw/                                 <- IMMUTABLE RAW DATA STORE (Read-Only)
│   ├── track_a/
│   │   ├── shanghai/
│   │   │   ├── data.zip                 <- Original acquired distribution archive
│   │   │   └── extracted/               <- Verified, safely extracted patient trajectories
│   │   ├── diatrend/                    <- Reserved for credentialed ingestion
│   │   └── hupa_ucm/                    <- Reserved for selective multimodal ingestion
│   ├── track_b/
│   │   ├── uci_diabetes_130/
│   │   │   ├── dataset_diabetes.zip     <- Original acquired distribution archive
│   │   │   └── extracted/               <- Verified extracted tabular CSV datasets
│   │   ├── sidiap/                      <- Reserved for institutional transfer
│   │   └── diamond/                     <- Reserved for Vivli clinical trial data
│   └── supplementary/
├── processed/                           <- Reserved for downstream pipelines (P06+)
├── manifests/                           <- Schema, checksum, and verification manifests
└── acquisition_logs/                    <- Real-time network and integrity audit trails
```

---

## 4. Security & Safety Invariants

1. **Strict ZipSlip Traversal Rejection:** Any archive containing directory traversal sequences (`..`, absolute paths, leading delimiters) triggers immediate termination and quarantine.
2. **Forbidden File Extension Shield:** Archives containing potentially executable or active scripting payloads (`.exe`, `.bat`, `.cmd`, `.vbs`, `.sh`, `.ps1`) are blocked from filesystem write operations.
3. **Cryptographic Checksum Pinning:** All acquired binary archives and uncompressed tabular files must have their SHA-256 and MD5 hashes computed immediately upon receipt and recorded in `configs/datasets/acquisition_manifest.yaml`.
4. **Zero Clinical Data in Git:** In strict compliance with `.gitignore` and medical data protection regulations (GDPR / HIPAA), `data/raw/` is permanently excluded from version control tracking. Only schema contracts and cryptographic hashes are tracked in Git.
