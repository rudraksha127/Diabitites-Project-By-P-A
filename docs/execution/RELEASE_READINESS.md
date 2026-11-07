# MIND-DM — Release Readiness Dashboard

This dashboard tracks the criteria required for product milestones, moving from internal developer baseline to commercial clinical deployment.

---

## 1. Milestone Roadmap Overview

- **M0: Discovery & Architecture Freeze** (Prompts V2-P00 to V2-P08) — *Active*
- **M1: Data Engine & Ingestion Core** (Prompts V2-P09 to V2-P16) — *Upcoming*
- **M2: Preprocessing, Leakage Guards & Pipeline Hardening** (Prompts V2-P17 to V2-P20)
- **M3: Modeling, Baseline Benchmarks & Evaluation** (Prompts V2-P21 to V2-P30)
- **M4: Clinical Safety, Calibration & Explainability Engine** (Prompts V2-P31 to V2-P35)
- **M5: Full-Stack Application Services & Clinician UX** (Prompts V2-P36 to V2-P41)
- **M6: Production Hardening, Security, IaC & Regulatory Dossier** (Prompts V2-P42 to V2-P48)

---

## 2. Release Gate Checklist

### Gate 1: Architecture & Data Integrity Gate (Target: Post V2-P16)
- [x] Legacy repository audited, classified, and tagged (`v1.0-legacy-p20-baseline`).
- [x] Test suite passing 100% (338/338 tests on Python 3.12).
- [ ] Canonical data schemas versioned and validated against Pydantic models.
- [ ] 5-tier medication semantics engine implemented and tested.
- [ ] Synthetic outpatient cohort generator operating without data leakage.

### Gate 2: Modeling & Scientific Rigor Gate (Target: Post V2-P30)
- [ ] Patient-level clustered train/validation/test splits with deterministic seeds.
- [ ] Zero future data leakage across temporal sequences and imputation steps.
- [ ] Boosted tree and baseline benchmarks reproduced with statistical significance tests (Wilcoxon signed-rank).
- [ ] Deep sequence models (LSTM/GRU) documented with research asset caveats.

### Gate 3: Clinical Safety & Uncertainty Gate (Target: Post V2-P35)
- [ ] Conformal prediction intervals calibrated (marginal coverage >= 90%).
- [ ] Expected Calibration Error (ECE) evaluated across demographic subgroups.
- [ ] Clinical explainability modules providing transparent, verifiable feature contributions.
- [ ] Strict Non-Device CDS boundaries programmatically enforced in API layers.

### Gate 4: Production & Compliance Gate (Target: Post V2-P48)
- [ ] India sovereign cloud IaC templates complete and tested.
- [ ] Multi-tenant isolation verified with tenant leakage penetration tests.
- [ ] End-to-end audit logging for all PHI access events.
- [ ] Complete regulatory technical dossier (CDSCO / FDA CDS guidance) compiled.
