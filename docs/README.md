# MIND-DM: Master Documentation Knowledge Center

Welcome to the **MIND-DM** (*Medication-Aware Longitudinal Diabetes Management*) Master Documentation Suite.

> [!IMPORTANT]
> **Dedicated Research Objectives Suite:**  
> All 5 core research objectives (O1 to O5), executable experiment scripts, interactive Google Colab/Jupyter notebooks, benchmark reports, and multi-dataset cross-validation results are organized in the dedicated workspace directory:  
> 🔗 **[`../research_objectives_suite/README.md`](../research_objectives_suite/README.md)**  
> 📊 **Multi-Dataset Cross-Validation Matrix:** [`../research_objectives_suite/CROSS_DATASET_BENCHMARK_MATRIX.md`](../research_objectives_suite/CROSS_DATASET_BENCHMARK_MATRIX.md)

---

MIND-DM is a clinical research and decision-support engineering platform designed to assist Registered Medical Practitioners (RMPs) in monitoring, predicting, and reviewing glycemic volatility, medication adherence, and complication risks in adult Type 2 Diabetes Mellitus (T2DM).

---

## The Master 14 Core Documentation Suite

The complete scientific research lifecycle, algorithmic program, system architecture, clinical governance, and production operations are synthesized into **14 definitive master documents**:

```mermaid
flowchart TD
    subgraph STRATEGY["I. Research Foundation & Literature"]
        D1["01 · Master Research Strategy & Problem Definition"]
        D2["02 · Systematic Literature Review & Evidence Matrix"]
        D3["03 · Research Methodology & Experimental Protocol"]
    end

    subgraph DATA_ENG["II. Data Engineering & Governance"]
        D4["04 · Clinical Dataset Registry & Data Governance"]
        D5["05 · Signal Quality, Sensor Lag & Missingness Engine"]
        D6["06 · Medication Ledger & Response Pattern Intelligence"]
    end

    subgraph AI_CORE["III. AI Modeling & Validation"]
        D7["07 · AI Modeling Program (Baselines, Boosting, Temporal)"]
        D8["08 · Model Evaluation, Calibration & Conformal Uncertainty"]
    end

    subgraph SYSTEM_CLINICAL["IV. Systems, UX & Interoperability"]
        D9["09 · System Architecture, C4 Models & Data Flow"]
        D10["10 · Clinician Decision-Support Workspace & UX Spec"]
        D11["11 · Clinical Interoperability (FHIR R4 & ABDM Gateway)"]
    end

    subgraph DELIVERY["V. Operations & Scientific Paper"]
        D12["12 · Clinical Safety, Hazard Analysis & Regulatory Compliance"]
        D13["13 · Production Deployment, CI/CD & Operations Runbook"]
        D14["14 · Master Scientific Synthesis & Research Paper Manuscript"]
    end

    D1 --> D2 --> D3
    D3 --> D4 --> D5 --> D6
    D6 --> D7 --> D8
    D8 --> D9 --> D10
    D10 --> D11 --> D12
    D12 --> D13 --> D14
```

---

## Master Document Catalog

| Doc # | Master Document | Scope & Contents | Key Standards & Frameworks |
|:---:|:---|:---|:---|
| **01** | [`01_RESEARCH_STRATEGY.md`](01_RESEARCH_STRATEGY.md) | Clinical context of T2DM, formal definitions of Research Objectives O1–O5, intended use statement, and non-diagnostic regulatory boundaries. | CDSCO MDR 2017, US FDA 520(o) Non-Device CDS, STROBE-ML |
| **02** | [`02_LITERATURE_REVIEW_AND_PRIOR_ART.md`](02_LITERATURE_REVIEW_AND_PRIOR_ART.md) | PRISMA-compliant literature review across 171 screened studies (DeepGLU, GluNet, PatchTST), prior art benchmark matrices, and 5 core research gaps. | PRISMA 2020 Statement, Nature Med, IEEE JBHI, NeurIPS |
| **03** | [`03_RESEARCH_METHODOLOGY_PROTOCOL.md`](03_RESEARCH_METHODOLOGY_PROTOCOL.md) | Dual-track study design (Track A CGM vs Track B EHR), inviolable patient-disjoint non-leakage splits, Causal Index Time Guard, and testable hypotheses. | TRIPOD+AI, PROBAST Risk of Bias, Bootstrap Resampling |
| **04** | [`04_DATASET_REGISTRY_AND_GOVERNANCE.md`](04_DATASET_REGISTRY_AND_GOVERNANCE.md) | Clinical registry of Shanghai CGM, UCI 130 US Hospitals, and SYNTH_INDIA_T2D cohorts, PII/PHI de-identification, and runtime Pandera data contracts. | India DPDP Act 2023, US HIPAA Privacy Rule, ISO 27799 |
| **05** | [`05_SIGNAL_QUALITY_AND_MISSINGNESS.md`](05_SIGNAL_QUALITY_AND_MISSINGNESS.md) | Subcutaneous sensor lag modeling, PISA compression low artifact detection, informative missingness analysis, and Data Quality Index (DQI) safe abstention. | Che et al. GRU-D, Continuous Time State Estimation |
| **06** | [`06_MEDICATION_LEDGER_AND_RESPONSE_PATTERNS.md`](06_MEDICATION_LEDGER_AND_RESPONSE_PATTERNS.md) | Evidence-weighted medication hierarchy (Prescribed, Dispensed, Reported, Verified), MPR/PDC calculation, and pre/post non-causal trajectory inflection windows. | WHO ATC/DDD Ontology, ISPOR Adherence Standards |
| **07** | [`07_AI_MODELING_PROGRAM.md`](07_AI_MODELING_PROGRAM.md) | Continuum of models: statistical baselines (LOCF, AR-4), gradient boosted trees (CatBoost, LightGBM, XGBoost), recurrent networks (LSTM, GRU), and fusion. | PyTorch 2.x, CatBoost, XGBoost, LightGBM, ADR-001/011 |
| **08** | [`08_MODEL_EVALUATION_CALIBRATION_UNCERTAINTY.md`](08_MODEL_EVALUATION_CALIBRATION_UNCERTAINTY.md) | Audited empirical test metrics, Clarke Error Grid Analysis (99.4% Zone A+B), Brier scores, Expected Calibration Error (ECE < 0.04), and conformal prediction. | Split Conformal Prediction (1-alpha=0.90), Decision Curve Analysis |
| **09** | [`09_SYSTEM_ARCHITECTURE_DATA_FLOW.md`](09_SYSTEM_ARCHITECTURE_DATA_FLOW.md) | C4 Context/Container/Component diagrams, 11-stage clinical data flow, TimescaleDB hypertables, security isolation, and shadow-mode execution. | C4 Software Architecture, Twelve-Factor App, TimescaleDB |
| **10** | [`10_CLINICIAN_WORKSPACE_AND_UX_SPEC.md`](10_CLINICIAN_WORKSPACE_AND_UX_SPEC.md) | Detailed UX specification for the 8 patient workspace modules, SHAP feature attribution cards, early warning threshold tiers, and WCAG AA accessibility. | WCAG 2.1 AA, NHS Digital Service Manual, Next.js 14 |
| **11** | [`11_INTEROPERABILITY_FHIR_ABDM.md`](11_INTEROPERABILITY_FHIR_ABDM.md) | HL7 FHIR R4 resource mappings (`MedicationRequest`, `Observation`), India ABDM Milestones 1–3, RESTful endpoint catalog, and RFC 7807 error taxonomy. | HL7 FHIR Release 4, ABDM 2.0, RFC 7807 Problem Details |
| **12** | [`12_CLINICAL_SAFETY_AND_REGULATORY.md`](12_CLINICAL_SAFETY_AND_REGULATORY.md) | ISO 14971 clinical hazard register, IEC 62304 Class B software lifecycle, IMDRF SaMD categorization, and demographic fairness parity audit across age/sex. | ISO 14971:2019, IEC 62304 Class B, Equalized Odds Parity |
| **13** | [`13_DEPLOYMENT_DEVOPS_OPERATIONS.md`](13_DEPLOYMENT_DEVOPS_OPERATIONS.md) | Split hosting runbook (Vercel Edge Frontend + Render Docker Backend), multi-stage Docker build, CI/CD pipelines, and SRE disaster recovery protocols. | Docker Multi-Stage, GitHub Actions, SRE Runbook |
| **14** | [`14_RESEARCH_SYNTHESIS_AND_PAPER.md`](14_RESEARCH_SYNTHESIS_AND_PAPER.md) | Full peer-reviewed academic research paper manuscript: Abstract, Introduction, Methods, Empirical Results, Discussion, Limitations, and Clinical Roadmap. | Nature Digital Medicine / JAMIA Format, TRIPOD+AI |

---

## Traceability & Navigation Matrix

For detailed tracing from Research Objectives O1–O5 down to specific code modules and UI screens, refer to:
- [`RESEARCH_OBJECTIVE_TRACEABILITY.md`](RESEARCH_OBJECTIVE_TRACEABILITY.md)

---

## Preserved Archive
All legacy development sprint notes and individual micro-task logs (Phases V2-P01 through V2-P47) remain permanently preserved in the root archive `docs_archive_backup.zip`.
