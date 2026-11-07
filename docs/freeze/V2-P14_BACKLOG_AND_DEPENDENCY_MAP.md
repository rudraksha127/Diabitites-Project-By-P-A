# MIND-DM — Implementation Backlog & Phased Dependency Map

**Document Identifier:** `V2-P14-DEP-01`  
**Classification:** Program Management & Engineering Roadmap  
**Total Roadmap Scope:** 49 Discrete Prompts across 6 Strategic Phases  
**Current Progress:** 15 / 49 Prompts Completed (30.6% Overall Program Progress)  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Program Phase Overview & Progress Scorecard

```
+----------------------------------------------------------------------------------------------------+
|                               MIND-DM PROGRAM IMPLEMENTATION ROADMAP                               |
+------------------------------------+-----------------------+---------------------+-----------------+
| Phase                              | Prompt Range          | Prompts / Status    | Phase Progress  |
+------------------------------------+-----------------------+---------------------+-----------------+
| Phase 1: Discovery & Research      | V2-P00 to V2-P03      | 4 Prompts           | 100% COMPLETE    |
| Phase 2: Product & Specification   | V2-P04 to V2-P08      | 5 Prompts           | 100% COMPLETE    |
| Phase 3: Architecture & Design     | V2-P09 to V2-P14      | 6 Prompts           | 100% COMPLETE    |
| Phase 4: Data Platform Pipeline    | V2-P15 to V2-P20      | 6 Prompts           | Ready to Begin  |
| Phase 5: Modeling & ML Governance  | V2-P21 to V2-P35      | 15 Prompts          | Queued          |
| Phase 6: Application & Production  | V2-P36 to V2-P48      | 13 Prompts          | Queued          |
+------------------------------------+-----------------------+---------------------+-----------------+
| TOTAL PROGRAM PROGRESS             | V2-P00 to V2-P48      | 15 / 49 Completed   | 30.6% COMPLETE  |
+------------------------------------+-----------------------+---------------------+-----------------+
```

---

## 2. Dependency Flow Architecture

```mermaid
flowchart TD
    subgraph P1to3["COMPLETED: Phases 1, 2 & 3 (Specification Baseline)"]
        P00["P00: Legacy Audit"] --> P01["P01: Prior Art"]
        P01 --> P02["P02: Clinical Discovery"]
        P02 --> P03["P03: Regulatory Class"]
        P03 --> P04["P04: Master PRD v2.0"]
        P04 --> P05["P05: RBAC/ABAC"]
        P04 --> P06["P06: Workflows"]
        P06 --> P07["P07: UI Registry"]
        P07 --> P08["P08: Design System"]
        P04 --> P09["P09: Architecture ADRs"]
        P09 --> P10["P10: Data Model ERD"]
        P10 --> P11["P11: API Contracts"]
        P11 --> P12["P12: Threat Model"]
        P12 --> P13["P13: QA Strategy"]
        P13 --> P14["P14: Spec Freeze Baseline"]
    end

    subgraph P4["NEXT: Phase 4 — Data Platform Pipeline"]
        P14 --> P15["P15: Dataset Registry"]
        P15 --> P16["P16: Data Acquisition"]
        P16 --> P17["P17: Schema Inspection"]
        P17 --> P18["P18: Ingestion Pipeline"]
        P18 --> P19["P19: Normalization"]
        P19 --> P20["P20: Data Quality"]
    end

    subgraph P5["Phase 5 — Modeling & ML Governance"]
        P20 --> P21["P21: Cohort Gate"]
        P21 --> P22["P22: Target Labels"]
        P22 --> P23["P23: Split Protocol"]
        P23 --> P24["P24: Statistical Baselines"]
        P24 --> P25["P25: Boosted Trees"]
        P25 --> P27["P27: Recurrent Models"]
        P27 --> P29["P29: Temporal Fusion"]
        P29 --> P31["P31: Conformal Calibration"]
        P31 --> P35["P35: External Validation"]
    end

    subgraph P6["Phase 6 — Application & Production"]
        P14 -.-> P36["P36: App Foundation"]
        P35 --> P43["P43: Model API"]
        P36 --> P37["P37: Identity Auth"]
        P37 --> P38["P38: Patient Timeline"]
        P38 --> P40["P40: Clinician Dashboard"]
        P40 --> P45["P45: Security Hardening"]
        P45 --> P46["P46: Playwright Browser QA"]
        P46 --> P47["P47: CI/CD Deployment"]
        P47 --> P48["P48: Pilot Launch"]
    end
```

---

## 3. Immediate Implementation Backlog: Phase 4 (Data Platform Pipeline)

With Phase 3 complete and frozen, the immediate backlog comprises Phase 4:

1. **`V2-P15_DATASET_REGISTRY_LICENSING_AND_ACCESS`:**
   - Formal registry of research datasets (Shanghai CGM, MIMIC-IV Clinical, synthetic Indian outpatient cohort).
   - License compliance verification (MIMIC DUA, PhysioNet, Creative Commons) and access control checklists.
2. **`V2-P16_DATA_ACQUISITION_AND_INTEGRITY`:**
   - Download scripts, SHA-256 integrity verification, air-gapped storage landing.
3. **`V2-P17_SCHEMA_INSPECTION_AND_VARIABLE_MAPPING`:**
   - Source-to-canonical schema mapping rules; mapping Indian lab test names to LOINC and RxNorm.
4. **`V2-P18_INGESTION_AND_CANONICAL_EVENT_PIPELINE`:**
   - High-throughput ingestion engine implementing Pydantic validation, dual representation, and atomic rollback.
5. **`V2-P19_TEMPORAL_NORMALIZATION_UNITS_AND_TERMINOLOGY`:**
   - Timestamp alignment, 4-tier decoupling enforcement, and SI unit harmonization (mg/dL <-> mmol/L).
6. **`V2-P20_DATA_QUALITY_MISSINGNESS_NOISE_AND_IRREGULARITY`:**
   - Outlier detection, missingness indicators, and signal-to-noise ratio filters.
