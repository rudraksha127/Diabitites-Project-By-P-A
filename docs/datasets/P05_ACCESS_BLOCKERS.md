# MIND-DM: Access Blockers, Credentialing Requirements & Institutional Governance
## Document ID: `P05_ACCESS_BLOCKERS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 05 of 54 — Dataset Acquisition & Integrity Verification  
**Document Version:** 1.0.0  
**Status:** Active Governance Register  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Compliance Standard:** ICH-GCP | HIPAA Privacy Rule 45 CFR Part 160/164 | GDPR Articles 9 & 89  
**Foundation References:** [P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md) | [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md) | [acquisition_status.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/acquisition_status.yaml)

---

## 1. Governance Architecture & Access Principles

In strict adherence to international biomedical research ethics and legal covenants, **MIND-DM prohibits any attempt to bypass access controls, spoof researcher identity, or crawl restricted patient records without authorized institutional sign-off.**

Where a clinical dataset is gated behind credentialing or institutional data use agreements, this document establishes the precise regulatory status, credentialing pathway, estimated review latency, and engineering contingency.

```mermaid
flowchart TD
    subgraph Governance["Institutional & Credentialing Gates"]
        G1["PhysioNet Credentialed Tier (CITI Certification)"]
        G2["Vivli Clinical Research Platform (SAP + DUA)"]
        G3["IDIAPJGol Ethical Committee (IRB/CEIC Protocol)"]
    end

    subgraph Blocked["Managed Access Blockers"]
        B1["DiaTrend (PhysioNet)"]
        B2["MIMIC-IV (PhysioNet)"]
        B3["DIAMOND Trial (Vivli)"]
        B4["SIDIAP Registry (Catalonia)"]
    end

    subgraph Mitigation["MIND-DM Continuous Development Safeguards"]
        M1["Synthetic Contract Mocking (data_contracts / schemas.py)"]
        M2["Public Benchmarks as Surrogates (Shanghai T1D/T2D, UCI 130)"]
        M3["Automated Data Ingestion Pipelines Ready for Token Injection"]
    end

    G1 --> B1 & B2
    G2 --> B3
    G3 --> B4
    B1 & B2 & B3 & B4 --> Mitigation
```

---

## 2. Category B: Credential-Gated Datasets (PhysioNet)

### 2.1 DiaTrend: Wearable Sensor Dataset for Diabetes
* **Hosting Organization:** MIT Laboratory for Computational Physiology / PhysioNet.
* **Repository Endpoint:** `https://physionet.org/content/diatrend/1.0.0/`
* **Current Access Status:** `ACCESS_BLOCKED_CREDENTIAL_REQUIRED`
* **Access Requirements:**
  1. Completion of CITI Program training course: *"Data or Specimens Only Research"* or equivalent biomedical human subjects curriculum.
  2. Active PhysioNet registered user account with institutional affiliation verification.
  3. Electronic signature on PhysioNet Credentialed Health Data Use Agreement (forbidding re-identification, third-party distribution, and linkage to identifying external databases).
* **Estimated Lead Time:** 1 to 2 weeks for credential review by MIT PhysioNet staff.
* **Mitigation / Contingency:** Track A models are fully developed and benchmarked on `ShanghaiT2DM` ($N=105$) and `ShanghaiT1DM` ($N=12$), with `HUPA-UCM` serving as multimodal surrogate. When DiaTrend credentials are authenticated, the acquisition pipeline [`scripts/datasets/acquire_datasets.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/scripts/datasets/acquire_datasets.py) will ingest the data using user-supplied session tokens without codebase refactoring.

---

### 2.2 MIMIC-IV: Medical Information Mart for Intensive Care
* **Hosting Organization:** MIT PhysioNet & Beth Israel Deaconess Medical Center.
* **Repository Endpoint:** `https://physionet.org/content/mimiciv/2.2/`
* **Current Access Status:** `ACCESS_BLOCKED_CREDENTIAL_REQUIRED`
* **Access Requirements:**
  1. CITI Training: *"Data or Specimens Only Research"* (Certificate ID verification).
  2. PhysioNet Credentialed Researcher verification with institutional supervisor or faculty endorsement.
  3. Acceptance of PhysioNet Credentialed Data Use Agreement v1.5.0.
* **Estimated Lead Time:** 1 to 3 weeks.
* **Mitigation / Contingency:** Inpatient acute glycemic response modeling is benchmarked using `UCI Diabetes 130-US Hospitals` ($N=71,518$ patients, 101,766 encounters), which is already acquired, verified, and extracted in `data/raw/track_b/uci_diabetes_130/extracted/`.

---

## 3. Category C: Institutional & Ethics-Gated Datasets

### 3.1 SIDIAP: Information System for Research in Primary Care (Catalonia)
* **Hosting Organization:** Institut Universitari d'Investigació en Atenció Primària Jordi Gol (IDIAPJGol), Barcelona, Spain.
* **Current Access Status:** `ACCESS_BLOCKED_INSTITUTIONAL_APPROVAL_REQUIRED`
* **Access Requirements:**
  1. Formal research protocol drafting aligned with SIDIAP Scientific Committee guidelines.
  2. Protocol evaluation and formal ethical approval from Clinical Research Ethics Committee (CEIC / IRB).
  3. Feasibility assessment by SIDIAP technical data managers and formal fee/resource quotation.
  4. Execution of bilateral Data Transfer Agreement (DTA) governing pseudonymized data custody.
  5. Ingestion restricted to Secure Analytical Environment (Trusted Research Environment - TRE).
* **Estimated Lead Time:** 3 to 6 months.
* **Risk Assessment:** High latency; external institutional governance dependencies.
* **Mitigation / Contingency:** MIND-DM implements the OMOP Common Data Model (CDM) interface contracts for SIDIAP. Data contracts in [`src/mind_dm/data_engineering/schemas.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/schemas.py) and synthetic unit test generators guarantee that all Track B deterioration pipelines run against standard schema mocks until institutional data transfer occurs.

---

### 3.2 DIAMOND: Multiple Daily Injections and CGM in Diabetes Clinical Trial
* **Hosting Organization:** Jaeb Center for Health Research / Vivli Center for Global Clinical Research Data.
* **Repository Endpoint:** `https://vivli.org`
* **Current Access Status:** `ACCESS_BLOCKED_INSTITUTIONAL_APPROVAL_REQUIRED`
* **Access Requirements:**
  1. Submission of formal research proposal and Statistical Analysis Plan (SAP) via Vivli portal.
  2. Independent Review Panel (IRP) scientific review and approval.
  3. Data Use Agreement signed by authorized university or institutional signatory.
  4. Analysis conducted inside Vivli Secure Analytical Environment or approved local encrypted enclave.
* **Estimated Lead Time:** 8 to 12 weeks.
* **Mitigation / Contingency:** The hierarchical multi-scale fusion architecture (Track A CGM dynamics paired with serial $\text{HbA}_{1c}$) is validated using synthetic longitudinal multi-scale fixtures and the open Shanghai datasets.

---

## 4. Next Steps & Credential Management Pathway

1. **Researcher Action Items:** Designated investigators must complete CITI biomedical modules and submit PhysioNet credentialing requests.
2. **Environment Variable Injection:** When credentials become available, authentication tokens are injected strictly via local `.env` (`PHYSIONET_TOKEN`) and never hardcoded in scripts or committed to Git.
3. **Audit Trail Maintenance:** Any future credentialed or institutional download must register in [`configs/datasets/acquisition_status.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/acquisition_status.yaml) and update the cryptographic manifest.
