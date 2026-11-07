# MIND-DM — Test Evidence Index

This document catalogs and indexes all automated testing suites, execution runs, test matrices, and verification evidence across the repository.

---

## 1. Baseline Test Suite Verification (Tag `v1.0-legacy-p20-baseline`)

- **Execution Date:** 2026-11-07 09:07:30 UTC+5:30
- **Runner:** Python 3.12 64-bit (`py -3.12 -m pytest`)
- **Total Tests Collected:** 338
- **Total Tests Passed:** 338 (100% pass rate, 0 failures, 0 errors, 0 skips)
- **Execution Time:** 15.68 seconds

---

## 2. Test Category Breakdown

| Test Domain | Target Path | Test Count | Pass Rate | Core Invariants Verified |
|:---|:---|:---:|:---:|:---|
| **Baselines** | `tests/baselines/` | 20 | 100% | Mean, Median, LOCF, Linear, Logistic, Cox PH baselines, bootstrap CIs, seed determinism |
| **Boosting** | `tests/boosting/` | 34 | 100% | XGBoost, CatBoost, LightGBM init, training, prediction, feature importances, leakage checks |
| **Contracts & Schemas** | `tests/contracts/` | 18 | 100% | Canonical schemas, dataset registry, strict typing, schema violations rejected |
| **Data Engineering** | `tests/data_engineering/` | 28 | 100% | Consistency, deduplication, timestamp normalization, unit harmonization (mg/dL vs mmol/L) |
| **Datasets** | `tests/datasets/` | 26 | 100% | Acquisition hashes, schema inspection, integrity constraints, experimental freeze |
| **Deep Learning (Research)** | `tests/lstm/`, `tests/gru/` | 53 | 100% | Sequence padding, temporal isolation, forward pass, inference reproducibility |
| **Labeling** | `tests/labeling/` | 27 | 100% | Horizon definition, patient clustering, censoring, zero future leakage |
| **Missingness & Imputation** | `tests/missingness/` | 19 | 100% | Missingness indicators, elapsed time representation, mask topology, validation privacy |
| **Optimization** | `tests/optimization/` | 18 | 100% | Optuna study reproducibility, search spaces, model selection policy, artifact reload |
| **Preprocessing & Pipelines** | `tests/preprocessing/` | 27 | 100% | Scalers on train-only, split safety, leakage guards, pipeline orchestrator |
| **Profiling** | `tests/profiling/` | 9 | 100% | Statistical profiling, summary statistics generation, distribution bounds |
| **Signal Quality** | `tests/signal_quality/` | 18 | 100% | PISA candidate detection, sensor compression plateau, rate of change bounds, preservation |
| **Temporal Encoding** | `tests/temporal/` | 31 | 100% | Event ordering, fixed grid adapters, sequence auditor, session boundary detection |
| **Unit & Platform** | `tests/unit/` | 9 | 100% | Provenance hashes, experiment configs, tracking, seed invariance |
| **TOTAL** | — | **338** | **100%** | Comprehensive regression baseline established |

---

## 3. Continuous Verification Policy

1. Every pull request and prompt checkpoint must run the full test suite.
2. No breaking modifications to canonical data schemas without versioned schema migration tests.
3. Every new ML model or pipeline component must implement explicit data leakage tests (asserting no test set statistics leak into train set preprocessors).
