# MIND-DM — Project State & Execution Dashboard

**Project Name:** MIND-DM — Medication-Aware Longitudinal Diabetes Management System  
**Product Class:** Clinician-facing decision-support & longitudinal clinical intelligence platform  
**Initial Clinical Focus:** Adult Type 2 Diabetes Mellitus (T2DM) Outpatient Follow-up (India-first B2B)  
**Current Date:** 2026-11-08  
**Current Phase:** Phase 6 — Application Foundation, QA & Pilot Launch (12 of 13 Prompts Complete; 48/49 Stages Total - 97.96%)  
**Active Prompt:** `V2-P48_PILOT_SITE_TRAINING_AND_ROLLOUT` (Up Next)  
**Git Baseline Commit:** `9c1c34a`  
**Git Tag Baseline:** `v1.0-legacy-p20-baseline`  
**Working Directory:** `c:\Users\lucky\OneDrive\Desktop\Diabities by Ankita Ma'am`  

---

## 1. Prompt Execution Status Matrix (V2-P00 to V2-P48)

| Prompt ID | Name | Phase | Gate Status | Completion Date | Evidence Artifacts |
|:---|:---|:---|:---:|:---:|:---|
| **V2-P00** | Repository and Legacy Audit | Discovery | **PASS (w/ Blockers)** | 2026-11-06 | `REPOSITORY_AUDIT_MANIFEST.json`, `V2-P00_REPOSITORY_AUDIT_REPORT.md` |
| **V2-P01** | Prior Art and Research Gap Analysis | Discovery | **PASS** | 2026-11-06 | `docs/research/V2-P01_*.md`, `V2-P01_COMPLETION_REPORT.md` |
| **V2-P02** | Customer Discovery and Workflow Mapping | Discovery | **PASS (Field Pending)** | 2026-11-07 | `docs/discovery/V2-P02_*.md`, `V2-P02_COMPLETION_REPORT.md` |
| **V2-P03** | Intended Use, Regulatory & Safety Classification | Discovery | **PASS** | 2026-11-07 | `docs/regulatory/V2-P03_*.md`, `V2-P03_COMPLETION_REPORT.md` |
| **V2-P04** | Product Strategy and Master PRD Freeze | Specification | **PASS** | 2026-11-07 | `docs/product/V2-P04_*.md`, `V2-P04_COMPLETION_REPORT.md` |
| **V2-P05** | Roles, Permissions and Organization Model | Specification | **PASS** | 2026-11-07 | `docs/security/V2-P05_*.md`, `V2-P05_COMPLETION_REPORT.md` |
| **V2-P06** | End-to-End Workflows and Business Rules | Specification | **PASS** | 2026-11-07 | `docs/workflows/V2-P06_*.md`, `V2-P06_COMPLETION_REPORT.md` |
| **V2-P07** | Page, Module and Control Inventory | Specification | **PASS** | 2026-11-07 | `docs/ui/V2-P07_*.md`, `V2-P07_COMPLETION_REPORT.md` |
| **V2-P08** | UX Research, Prototype and Design System | Specification | **PASS** | 2026-11-07 | `docs/ui/V2-P08_*.md`, `V2-P08_COMPLETION_REPORT.md` |
| **V2-P09** | Architecture Options and ADR | Architecture | **PASS** | 2026-11-07 | `docs/architecture/V2-P09_*.md`, `docs/adr/ADR-003_*.md`, `V2-P09_COMPLETION_REPORT.md` |
| **V2-P10** | Canonical Data Model and ERD | Architecture | **PASS** | 2026-11-07 | `docs/data_model/V2-P10_*.md`, `V2-P10_COMPLETION_REPORT.md` |
| **V2-P11** | API and Integration Contracts | Architecture | **PASS** | 2026-11-07 | `docs/api/V2-P11_*.md`, `V2-P11_COMPLETION_REPORT.md` |
| **V2-P12** | Security, Privacy and Threat Model | Architecture | **PASS** | 2026-11-07 | `docs/security/V2-P12_*.md`, `V2-P12_COMPLETION_REPORT.md` |
| **V2-P13** | QA, Test and Clinical Validation Spec | Architecture | **PASS** | 2026-11-07 | `docs/qa/V2-P13_*.md`, `V2-P13_COMPLETION_REPORT.md` |
| **V2-P14** | Documentation and Specification Freeze | Architecture | **PASS** | 2026-11-07 | `docs/freeze/V2-P14_*.md`, `V2-P14_COMPLETION_REPORT.md` |
| **V2-P15** | Dataset Registry, Licensing and Access | Data Platform | **PASS** | 2026-11-07 | `docs/datasets/V2-P15_*.md`, `V2-P15_COMPLETION_REPORT.md` |
| **V2-P16** | Data Acquisition and Integrity | Data Platform | **PASS** | 2026-11-07 | `data/manifests/V2-P16_*.json`, `docs/datasets/V2-P16_*.md`, `V2-P16_COMPLETION_REPORT.md` |
| **V2-P17** | Schema Inspection and Variable Mapping | Data Platform | **PASS** | 2026-11-07 | `docs/datasets/V2-P17_*.md`, `tests/datasets/test_variable_mapping.py`, `V2-P17_COMPLETION_REPORT.md` |
| **V2-P18** | Ingestion and Canonical Event Pipeline | Data Platform | **PASS** | 2026-11-07 | `src/mind_dm/data/ingestion/`, `docs/datasets/V2-P18_*.md`, `tests/ingestion/test_canonical_ingestion.py`, `V2-P18_COMPLETION_REPORT.md` |
| **V2-P19** | Temporal Normalization, Units & Terminology | Data Platform | **PASS** | 2026-11-07 | `src/mind_dm/data/normalization/`, `docs/datasets/V2-P19_*.md`, `tests/normalization/test_temporal_and_unit_normalization.py`, `V2-P19_COMPLETION_REPORT.md` |
| **V2-P20** | Data Quality, Missingness, Noise & Irregularity | Data Platform | **PASS (Phase 4 Closed)** | 2026-11-07 | `src/mind_dm/data/quality/`, `docs/datasets/V2-P20_*.md`, `tests/quality/test_data_quality_and_stress_testing.py`, `V2-P20_COMPLETION_REPORT.md` |
| **V2-P21** | Cohort and Data Feasibility Gate | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/data/cohort/`, `docs/datasets/V2-P21_*.md`, `tests/cohort/test_cohort_feasibility.py`, `V2-P21_COMPLETION_REPORT.md` |
| **V2-P22** | Outcome Label, Censoring & Target Engineering | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/labeling/target_engine.py`, `docs/datasets/V2-P22_*.md`, `tests/labeling/test_v2_p22_target_engineering.py`, `V2-P22_COMPLETION_REPORT.md` |
| **V2-P23** | Split and Experiment Protocol Freeze | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/mlops/split_protocol.py`, `data/manifests/V2-P23_SPLIT_MANIFEST.json`, `configs/experiments/V2-P23_*.yaml`, `docs/datasets/V2-P23_*.md`, `tests/mlops/test_v2_p23_split_freeze.py`, `V2-P23_COMPLETION_REPORT.md` |
| **V2-P24** | Statistical and Clinical Baselines | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/models/baselines/`, `docs/research/V2-P24_*.md`, `tests/baselines/test_v2_p24_clinical_baselines.py`, `V2-P24_COMPLETION_REPORT.md` |
| **V2-P25** | Boosted Tree Baselines | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/models/boosting/`, `configs/models/V2-P25_*.yaml`, `docs/research/V2-P25_*.md`, `tests/boosting/test_v2_p25_calibration_and_benchmarks.py`, `V2-P25_COMPLETION_REPORT.md` |
| **V2-P26** | Missingness Imputation Baselines | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/data_engineering/imputation/benchmark_engine.py`, `data/manifests/V2-P26_*.json`, `docs/research/V2-P26_*.md`, `docs/adr/ADR-010_*.md`, `tests/preprocessing/test_v2_p26_imputation_benchmarks.py`, `V2-P26_COMPLETION_REPORT.md` |
| **V2-P27** | Recurrent Temporal Models (Research) | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/models/recurrent/`, `configs/models/V2-P27_*.yaml`, `docs/research/V2-P27_*.md`, `docs/adr/ADR-011_*.md`, `tests/recurrent/test_v2_p27_recurrent_benchmarks.py`, `V2-P27_COMPLETION_REPORT.md` |
| **V2-P28** | Irregular Time Model Comparison | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/models/irregular_time/`, `data/manifests/V2-P28_*.json`, `docs/research/V2-P28_*.md`, `docs/adr/ADR-012_*.md`, `tests/temporal/test_v2_p28_irregular_time_benchmarks.py`, `V2-P28_COMPLETION_REPORT.md` |
| **V2-P29** | Medication-Aware Temporal Fusion | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/models/fusion/`, `scripts/benchmark_medication_temporal_fusion.py`, `data/manifests/V2-P29_*.json`, `docs/research/V2-P29_*.md`, `docs/adr/ADR-013_*.md`, `tests/fusion/test_v2_p29_medication_fusion.py`, `V2-P29_COMPLETION_REPORT.md` |
| **V2-P30** | Hyperparameter Tuning and Ablation | Modeling | **PASS** | 2026-11-07 | `src/mind_dm/optimization/tuning_study.py`, `data/manifests/V2-P30_*.json`, `docs/research/V2-P30_*.md`, `docs/adr/ADR-014_*.md`, `tests/optimization/test_v2_p30_tuning_and_ablation.py`, `V2-P30_COMPLETION_REPORT.md` |
| **V2-P31** | Calibration and Warning Threshold | Governance | **PASS** | 2026-11-07 | `src/mind_dm/evaluation/calibration.py`, `data/manifests/V2-P31_*.json`, `docs/research/V2-P31_*.md`, `docs/clinical/V2-P31_*.md`, `docs/adr/ADR-015_*.md`, `tests/calibration/test_v2_p31_calibration_and_thresholds.py`, `V2-P31_COMPLETION_REPORT.md` |
| **V2-P32** | Uncertainty, Data Sufficiency & Abstention | Governance | **PASS** | 2026-11-07 | `src/mind_dm/evaluation/abstention.py`, `data/manifests/V2-P32_ABSTENTION_RESULTS.json`, `docs/research/V2-P32_*.md`, `docs/clinical/V2-P32_*.md`, `docs/adr/ADR-016_*.md`, `tests/uncertainty/test_v2_p32_uncertainty_and_abstention.py`, `V2-P32_COMPLETION_REPORT.md` |
| **V2-P33** | Robustness, Shift and Subgroups | Governance | **PASS** | 2026-11-07 | `src/mind_dm/evaluation/robustness.py`, `data/manifests/V2-P33_ROBUSTNESS_RESULTS.json`, `docs/research/V2-P33_*.md`, `docs/clinical/V2-P33_*.md`, `docs/adr/ADR-017_*.md`, `tests/robustness/test_v2_p33_robustness_and_subgroups.py`, `V2-P33_COMPLETION_REPORT.md` |
| **V2-P34** | Explainability and Temporal Attribution | Governance | **PASS** | 2026-11-07 | `src/mind_dm/evaluation/explainability.py`, `scripts/run_v2_p34_explainability_and_attribution.py`, `data/manifests/V2-P34_EXPLAINABILITY_RESULTS.json`, `docs/research/V2-P34_*.md`, `docs/clinical/V2-P34_*.md`, `docs/adr/ADR-018_*.md`, `tests/explainability/test_v2_p34_explainability_and_attribution.py`, `V2-P34_COMPLETION_REPORT.md` |
| **V2-P35** | External Validation and Research Decision | Governance | **PASS (Phase 5 Closed)** | 2026-11-07 | `src/mind_dm/evaluation/external_validation.py`, `scripts/run_v2_p35_external_validation_and_decision.py`, `data/manifests/V2-P35_EXTERNAL_VALIDATION_RESULTS.json`, `configs/models/MODEL_REPRODUCIBILITY_BUNDLE_V2.json`, `docs/research/V2-P35_*.md`, `docs/model_cards/MODEL_CARD_V2_PARSIMONIOUS_CHAMPION.md`, `docs/adr/ADR-019_*.md`, `tests/validation/test_v2_p35_external_validation_and_decision.py`, `V2-P35_COMPLETION_REPORT.md` |
| **V2-P36** | Application Foundation and Design System | Application | **PASS** | 2026-11-07 | `src/mind_dm/api/app.py`, `src/mind_dm/client/`, `frontend/`, `docs/architecture/V2-P36_*.md`, `docs/adr/ADR-020_*.md`, `tests/api/test_v2_p36_application_foundation.py`, `frontend/src/tests/App.test.tsx`, `V2-P36_COMPLETION_REPORT.md` |
| **V2-P37** | Identity, Authorization & Org Isolation | Application | **PASS** | 2026-11-07 | `src/mind_dm/security/`, `src/mind_dm/api/routes/auth.py`, `docs/architecture/V2-P37_*.md`, `docs/adr/ADR-021_*.md`, `tests/security/test_v2_p37_authorization_and_isolation.py`, `V2-P37_COMPLETION_REPORT.md` |
| **V2-P38** | Patient Registry and Longitudinal Record | Application | **PASS** | 2026-11-07 | `src/mind_dm/registry/`, `src/mind_dm/api/routes/patients.py`, `frontend/src/components/patient/`, `docs/architecture/V2-P38_*.md`, `docs/adr/ADR-022_*.md`, `tests/registry/test_v2_p38_patient_registry_and_timeline.py`, `frontend/src/tests/PatientRegistry.test.tsx`, `V2-P38_COMPLETION_REPORT.md` |
| **V2-P39** | Medication Ledger and Imports | Application | **PASS** | 2026-11-07 | `src/mind_dm/medications/`, `src/mind_dm/api/routes/medications.py`, `frontend/src/components/medication/`, `docs/architecture/V2-P39_*.md`, `docs/adr/ADR-023_*.md`, `tests/medications/test_v2_p39_medication_ledger_and_imports.py`, `frontend/src/tests/MedicationLedger.test.tsx`, `V2-P39_COMPLETION_REPORT.md` |
| **V2-P40** | Clinician Dashboard and Review Queue | Application | **PASS** | 2026-11-08 | `src/mind_dm/clinical/`, `src/mind_dm/api/routes/clinical.py`, `frontend/src/components/dashboard/`, `docs/architecture/V2-P40_*.md`, `docs/adr/ADR-025_*.md`, `tests/clinical/test_v2_p40_clinician_dashboard_and_review_queue.py`, `frontend/src/tests/ClinicianDashboard.test.tsx`, `V2-P40_COMPLETION_REPORT.md` |
| **V2-P41** | Clinical Review, Followup and Audit | Application | **PASS** | 2026-11-08 | `src/mind_dm/clinical/`, `src/mind_dm/api/routes/clinical.py`, `frontend/src/components/dashboard/ClinicalReviewDispositionModal.tsx`, `docs/architecture/V2-P41_*.md`, `docs/adr/ADR-026_*.md`, `tests/clinical/test_v2_p41_clinical_review_followup_and_audit.py`, `frontend/src/tests/ClinicalReviewDisposition.test.tsx`, `V2-P41_COMPLETION_REPORT.md` |
| **V2-P42** | Optional Patient Contribution PWA | Application | **PASS** | 2026-11-08 | `src/mind_dm/patient_portal/`, `src/mind_dm/api/routes/portal.py`, `frontend/src/components/portal/`, `docs/architecture/V2-P42_*.md`, `docs/adr/ADR-027_*.md`, `tests/portal/test_v2_p42_patient_portal_pwa.py`, `frontend/src/tests/PatientPortal.test.tsx`, `V2-P42_COMPLETION_REPORT.md` |
| **V2-P43** | Model API and Shadow-Mode Integration | Application | **PASS** | 2026-11-08 | `src/mind_dm/inference/`, `src/mind_dm/api/routes/inference.py`, `frontend/src/components/inference/`, `docs/architecture/V2-P43_*.md`, `docs/adr/ADR-028_*.md`, `tests/inference/test_v2_p43_model_api_shadow_mode.py`, `frontend/src/tests/ModelStatusDashboard.test.tsx`, `V2-P43_COMPLETION_REPORT.md` |
| **V2-P44** | Optional FHIR and ABDM Interoperability | Application | **PASS** | 2026-11-08 | `src/mind_dm/interop/`, `src/mind_dm/api/routes/interop.py`, `frontend/src/components/interop/`, `docs/architecture/V2-P44_*.md`, `docs/adr/ADR-029_*.md`, `tests/interop/test_v2_p44_fhir_abdm_interop.py`, `frontend/src/tests/AbdmFhirConsole.test.tsx`, `V2-P44_COMPLETION_REPORT.md` |
| **V2-P45** | Security, Privacy & Reliability Hardening | Production | **PASS** | 2026-11-08 | `src/mind_dm/security/`, `docs/security/V2-P45_*.md`, `docs/runbooks/V2-P45_*.md`, `docs/architecture/V2-P45_*.md`, `docs/adr/ADR-030_*.md`, `tests/security/test_v2_p45_security_hardening.py`, `V2-P45_COMPLETION_REPORT.md` |
| **V2-P46** | Playwright & DevTools Full Browser QA | QA | **PASS** | 2026-11-08 | `frontend/e2e/`, `docs/qa/V2-P46_*.md`, `docs/adr/ADR-031_*.md`, `docs/architecture/V2-P46_*.md`, `V2-P46_COMPLETION_REPORT.md` |
| **V2-P47** | CI/CD, Deployment, Monitoring, Backup & Rollback | Production | **PASS** | 2026-11-08 | `.github/workflows/`, `catalyst.json`, `Dockerfile`, `frontend/wrangler.toml`, `scripts/ops/`, `docs/ops/`, `docs/runbooks/`, `docs/adr/ADR-032_*.md`, `tests/ops/`, `V2-P47_COMPLETION_REPORT.md` |
| **V2-P48** | Pilot Readiness and Final Handoff | Production | PENDING | — | — |

---

## 2. Test Suite & Verification Baseline

- **Active Test Runners:** Python 3.12 (`py -3.12 -m pytest tests/`) + Vitest (`npm test` in `frontend/`) + Playwright (`npm run test:e2e` in `frontend/`)
- **Total Passing Tests:** 626 / 626 Python pytest passing (100%) + 37 / 37 Vitest frontend passing (100%) + 9 / 9 Playwright browser E2E passing (100%) [672 Total Tests Passing]
- **Execution Speed:** ~23.5s Python + ~2.0s Vitest + ~13.6s Playwright
- **Test Modules Monitored:**
  - `tests/ops/` (GitHub Actions CI/CD workflows, Cloudflare Pages edge config & headers, Zoho Catalyst sovereign AppSail container specs with non-root UID 10001, Alembic database migration expand/contract dry-run and pending checks, Prometheus metrics endpoint /api/v1/system/metrics with zero-PHI assertion, AES-256-GCM sovereign encrypted backup snapshot creation and restore verification satisfying RPO < 5m and RTO < 15m, and automated canary rollback drill demonstrating zero-downtime recovery with zero data loss in 0.3159s)
  - `tests/security/` (Deny-by-default authentication, server-derived identity derivation, anti-IDOR cross-tenant boundary isolation, RMP-only statutory encounter signing, encounter record immutability 409 Conflict, dual-custody break-glass emergency elevation, self-approval prevention 422, JTI token revocation deny-list, SHA-256 tamper-evident chained audit ledger with automated regex PHI scrubbing, sliding-window rate limiting middleware with tiered quotas AUTH/WRITE/READ and 429 Retry-After, anti-brute-force account lockout after 5 consecutive failures, deep recursive scrubbing of Indian identifiers Phone/Aadhaar/PAN/ABHA/JWT, DPDP Act 2023 Sec 12 Two-Phase Cryptographic Dissociation harmonized with NMC 3-year record retention rule, magic-byte anti-polyglot/executable file upload inspection, sovereign cloud AES-256-GCM backup snapshots with automated restore drills RTO < 15m and RPO < 5m, and quarterly least-privilege access reviews)
  - `tests/interop/` (Statutory non-certification acceptance gate asserting is_official_nha_certified=False, NRCeS NDHM FHIR R4 profile conformance for Patient, Observation, MedicationStatement, DocumentBundle, and Provenance, LOINC and RxNorm/SNOMED CT coding crosswalk, 5-tier medication semantic hierarchy with is_inferred_ingestion=False extension, 4-tier decoupled timestamps effectiveDateTime != issued, ABDM Milestone M1 ABHA ID & address format verification with KYC simulation, Milestone M2 Health Information Provider patient discovery and care context generation, and non-causal vocabulary contract enforcement)
  - `tests/inference/` (Pinned research champion model card integrity v2.0-parsimonious-catboost-trial01 with SHA-256 hash d82e14a8..., validation Temperature Scaling T=0.849, split conformal coverage bounds alpha=0.10, warning cutoffs Red 0.75 / Amber 0.10 / Green 0.10, data sufficiency interception BR-CDS-003, resilient clinical heuristic fallback circuit breaker with sub-50ms latency, zero-PHI shadow audit logging with salted HMAC-SHA256 pseudonymization, live concordance synchronization with clinician disposition, RBAC role gating, and non-causal vocabulary contract enforcement)
  - `tests/portal/` (Patient self-reported SMBG & vitals with PATIENT_REPORTED source tagging and is_certified_lab=False, Tier 4 adherence preservation with is_inferred_ingestion=False, secure document upload with 10MB limit and SHA-256 provenance checksum, DPDP Act 2023 granular consent management, ABAC boundary isolation for patient viewers, non-causal vocabulary contract enforcement, and clinician overview viewing)
  - `tests/clinical/` (Clinician dashboard triage queue with 5 cohorts, 30s pre-visit summary with 4-card trajectory glance, non-device CDS evaluation with 90% conformal coverage, data sufficiency gates BR-CDS-003, non-causal vocabulary regex filtering, 4-state clinical disposition state machine, strict model snapshot separation, RMP-only disposition execution RBAC, mandatory override and dismissal rationale validation, consultation report export with SHA-256 provenance hash and statutory ethical signoff)
  - `tests/registry/` (Patient registration, HMAC-SHA256 phone hashing, masked display, multi-tenant isolation, deterministic duplicate detection, probabilistic candidate detection, anti-silent merge invariant, authorized RMP merge, unauthorized role merge rejection, auditable wrong-patient unmerge correction, wrong-patient encounter reassignment, longitudinal timeline with 4-tier timestamps and certified lab provenance, freshness categorization, and vital sign timeline sync)
  - `tests/security/` (Deny-by-default authentication, server-derived identity derivation, anti-IDOR cross-tenant boundary isolation, RMP-only statutory encounter signing, encounter record immutability 409 Conflict, dual-custody break-glass emergency elevation, self-approval prevention 422, JTI token revocation deny-list, SHA-256 tamper-evident chained audit ledger with automated regex PHI scrubbing)
  - `tests/api/` (FastAPI app factory, liveness/readiness health probes, system metadata & non-device CDS classification, authoritative 20-endpoint route inventory matrix, defensive security headers CSP/HSTS, correlation ID X-Request-ID propagation, RFC 7807 Problem Details error translation, automated PHI scrubbing for Indian identifiers, production configuration secret guard, resilient typed Python API client MindDmClient)
  - `tests/validation/` (Gate G6 independent cohort validation, internal random split external claim prohibition is_external_validation_claim=False, temporal split stability delta AUC <= 0.05, multi-site clinic evaluation, preserved negative findings on acute inpatient UCI-130 transfer, false alert burden per 100 consults <= 5.0 for Red tier, formal research decision synthesis, permanent non-device CDS assertion)
  - `tests/explainability/` (Exact TreeSHAP additivity residual <= 1e-4, risk accelerators and decelerators partitioning, relative importance percentage sum 100%, 4-tier timestamps and 5-tier medication semantics evidence provenance, assert_non_causal_language regex enforcement, 5% noise stability Spearman rho >= 0.90, bootstrap ranking stability rho >= 0.95, 30s glanceable clinical summary, permanent non-device CDS watermark)
  - `tests/robustness/` (Subgroup fairness evaluation, 95% bootstrap CIs, N<10 DPDP cell suppression, Benjamini-Hochberg FDR correction, demographic parity gates, predeclared perturbation stress suite, 30% lab missingness gate, Population Stability Index drift surveillance)
  - `tests/uncertainty/` (Split conformal classification at alpha=0.10, empirical coverage >=90.0%, non-empty set regularization, data sufficiency bounds BR-CDS-003, out-of-distribution physiological audit, 5-state delivery status, qualified warning cards)
  - `tests/calibration/` (Temperature scaling, Platt scaling, Isotonic regression, Brier score <= 0.12, ECE <= 0.05, Vickers Decision Curve Analysis net benefit, clinical warning tiers Green/Amber/Red)
  - `tests/optimization/` (Validation-only Optuna/grid search, Occam's parsimony selection policy, 5-seed stability std <= 0.0150, channel ablation, test Brier <= 0.12)
  - `tests/fusion/` (5-tier medication semantics, multi-channel temporal fusion, Beta-Binomial adherence variance, discordance metrics, validation Platt calibration)
  - `tests/temporal/` (Online-causality guard, fixed-grid sparsity audit, cadence dynamics features, continuous temporal attention mTAN, Go/No-Go memorandum)
  - `tests/recurrent/` (Causal index-time cutoff, GRU-D continuous decay monotonicity, variable-length padding masks, parameter efficiency -24.9%, clinical promotion gate)
  - `tests/preprocessing/` (Baseline imputation methods, provenance records, MCAR/MAR/Burst injection, anti-leakage partition isolation, reconstruction NRMSE/MAE, downstream risk discrimination, multi-modal strategy validation)
  - `tests/boosting/` (XGBoost, CatBoost, LightGBM, native NaN routing, scale_pos_weight, validation-only Platt calibration, Brier score <= 0.12)
  - `tests/baselines/` (LOCF, moving average, linear trend extrapolation, autoregressive AR-4, Ridge, Lasso, L2 Logistic Regression, Kaplan-Meier, clinical decision heuristics)
  - `tests/mlops/` (Patient partition disjointness, master seed invariance, preprocessing isolation audit, split manifest verification, experiment protocol validation)
  - `tests/labeling/` (5-state label taxonomy, absence-of-record censoring invariant, treatment escalation proxy prohibition, primary & sensitivity endpoints, temporal anti-leakage)
  - `tests/cohort/` (STROBE/CONSORT cohort attrition flow, distinct patient counting, mortality/hospice exclusions, T1D/T2D strict segregation, feasibility evaluator)
  - `tests/quality/` (Data quality, missingness indicators, delta-time, cadence metrics, PISA candidate heuristic, extreme value preservation, stress testing)
  - `tests/normalization/` (Timezone normalization, UCUM unit conversions, Hoelzel master formula, LOINC/RxNorm crosswalk, clinical deduplication)
  - `tests/ingestion/` (Canonical pipeline, idempotency, decoupled 4-tier timestamps, 5-tier medication semantics, rollback, quarantine, PII scrubbing)
  - `tests/datasets/` (Variable mapping crosswalk, unit conversions, biological boundary constraints, acquisition integrity)
  - `tests/test_baselines/` (Linear, Logistic, Random Walk, Baseline benchmarks)
  - `tests/test_boosting/` (XGBoost, CatBoost, LightGBM)
  - `tests/test_contracts/` (Dataset registry, canonical schema contracts)
  - `tests/test_data_engineering/` (Missingness, temporal encoding, signal quality, pipelines)
  - `tests/test_labeling/` (Prediction horizon targets, labeling semantics)
  - `tests/test_optimization/` (Optuna studies, parameter spaces)
  - `tests/test_reproducibility/` (Environment, seed invariance, hashes)
  - `tests/test_deep_learning/` (LSTM & GRU sequence adapters - research reference)

---

## 3. Operational Risk & Blockers Summary

| Blocker ID | Associated Decision | Root Cause | Impact | Autonomous Mitigation Strategy |
|:---|:---|:---|:---|:---|
| **B-001** | D-016 | Outpatient clinical T2DM partner not signed | Primary model training on real outpatient Indian EHR cannot proceed | Develop synthetic outpatient cohort fixtures matching DISHA/FHIR schemas; restrict real modeling to public research datasets (Shanghai, UCI 130) under research-only classification. |
| **B-002** | D-003, D-004 | Field clinician interviews cannot be fabricated | Cannot claim validated user interviews | Design rigorous interview protocols, screening guides, question matrices, and synthetic clinical workflow models; mark empirical clinic transcripts as pending human field deployment. |
| **B-003** | D-014 | SaMD / DISHA regulatory classification requires qualified legal sign-off | Product cannot be marketed as autonomous SaMD | Architecture designed strictly as Non-Device Clinical Decision Support (CDS) per US FDA Section 520(o)(1)(E) and CDSCO Medical Device Rules 2017 Decision Support guidance. Clinician has final medical authority. |

---

## 4. Architectural Boundaries Enforced

1. **No Autonomous Clinical Actions:** The system displays historical longitudinal trajectories, medication timelines, adherence indicators, and calibrated risk alerts. It never outputs autonomous dose adjustments or prescription generation.
2. **Track Segregation:** Track A (CGM short-term dynamics) and Track B (Longitudinal EHR outpatient deterioration) remain strictly segregated research and engineering lines.
3. **Research/Shadow Mode:** Machine learning predictions remain gated in shadow mode until prospective clinical validation gates are passed.
