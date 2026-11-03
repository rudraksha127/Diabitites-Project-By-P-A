# MIND-DM — Prompt 14: Integrated Preprocessing Pipeline Architecture & Execution Specification

## 1. Executive Summary & Purpose

The **Integrated Preprocessing Pipeline** of the **MIND-DM** (*Medication-Aware Longitudinal Diabetes Management*) project provides a unified, deterministic, and scientifically validated end-to-end framework transforming heterogeneous raw biomedical data into model-ready tensor and tabular representations. It solidifies the engineering methodologies established across Prompts 09 through 13 into an automated, idempotent Directed Acyclic Graph (DAG).

### Core Preprocessing Invariants:
1. **Raw and Canonical Immutability**: Neither raw source files ([`data/raw/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/raw/)) nor intermediate canonical records ([`data/canonical/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/canonical/)) are ever modified or deleted.
2. **Strict Split-Aware Isolation**: Scalers, normalizers, and encoders are fitted **strictly on the training split** ($S_{\text{train}}$). Frozen parameter objects transform validation ($S_{\text{val}}$) and test ($S_{\text{test}}$) sets without data snooping or distribution leakage.
3. **Temporal Anti-Leakage Guarantee**: For all observation windows $[t_0 - W, t_0]$, all records satisfy $t \le t_0$. No future observations or prediction labels are leaked or generated.
4. **No-Imputation Default Standard**: The native missingness representation ($X, M, \Delta, S, Q$) serves as the primary benchmark. Synthetic imputation is strictly isolated as a non-destructive comparative baseline.
5. **Lossless Record Reconciliation**: Every record dropped during quality filtering or eligibility screening is formally accounted for in the lineage ledger ($L_{\text{unaccounted}} = 0$).

---

## 2. Formal Directed Acyclic Graph (DAG) Specification

The preprocessing architecture operates as a 9-stage topological sequence implemented in [`IntegratedPreprocessingOrchestrator`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/orchestrator.py):

```mermaid
graph TD
    S01["Stage 01: Schema & Integrity Validation"] --> S02["Stage 02: Canonical Variable Mapping"]
    S02 --> S03["Stage 03: Timestamp & Unit Harmonization"]
    S03 --> S04["Stage 04: Deep Missingness Representation"]
    S04 --> S05["Stage 05: Temporal Sequence Engineering"]
    S05 --> S06["Stage 06: Signal Quality Intelligence"]
    S06 --> S07["Stage 07: Split-Aware Normalization"]
    S07 --> S08["Stage 08: Model-Ready Adapter Dispatch"]
    S08 --> S09["Stage 09: Manifest & Lineage Reconciler"]

    subgraph "Phase 1: Ingestion & Harmonization (P09-P10)"
        S01
        S02
        S03
    end

    subgraph "Phase 2: Representation & Quality (P11-P13)"
        S04
        S05
        S06
    end

    subgraph "Phase 3: Dispatch & Reproducibility (P14)"
        S07
        S08
        S09
    end
```

### Stage Details & Execution Contracts:

| Stage ID | Stage Name | Implementation Module | Invariants Enforced |
| :--- | :--- | :--- | :--- |
| **01** | `SCHEMA_VALIDATION` | [`validation.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/validation.py) | Upstream file existence, SHA-256 integrity, column type verification |
| **02** | `CANONICAL_MAPPING` | [`transformation_pipeline.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/transformation_pipeline.py) | 1:1 semantic translation to MIND-DM canonical schemas |
| **03** | `TIMESTAMP_UNIT_NORMALIZATION` | [`normalize_timestamps.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalize_timestamps.py) | ISO-8601 UTC timestamps, mg/dL standard units, monotonic validation |
| **04** | `MISSINGNESS_REPRESENTATION` | [`missingness/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/missingness/) | Binary observation masks ($M$), elapsed-time deltas ($\Delta$), cross-variable patterns |
| **05** | `TEMPORAL_SEQUENCE_ENGINEERING` | [`temporal/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/) | Disjoint sliding window segmentation, session identification, zero future leakage |
| **06** | `SIGNAL_QUALITY_ASSESSMENT` | [`signal_quality/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/) | Continuous quality scores ($Q \in [0, 1]$), PISA detection, sensor warmup/dropouts |
| **07** | `SPLIT_AWARE_NORMALIZATION` | [`normalization/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalization/) | Split partitioning ($S_{\text{train}}, S_{\text{val}}, S_{\text{test}}$), train-only fit, frozen parameter state |
| **08** | `MODEL_READY_ADAPTER_DISPATCH` | [`adapters/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/) | Tabular ML, LSTM/GRU, GRU-D, Transformer, and Event-based tensor emission |
| **09** | `MANIFEST_AND_LINEAGE` | [`artifact_manager.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/artifact_manager.py) | SHA-256 fingerprinting, record lineage reconciliation, artifact manifest export |

---

## 3. Configuration Management & Reproducibility

The entire pipeline is driven by configuration files located in [`configs/preprocessing/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/):
- [`pipeline.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/pipeline.yaml): Master pipeline orchestration, stage DAG activation, and directory paths.
- [`track_a.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/track_a.yaml): Lookback length ($W = 96$ steps / 24h), stride (4 steps / 1h), split ratios (70/15/15), and feature channels.
- [`track_b.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/track_b.yaml): Inpatient LOS bounds ($[1, 14]$ days), patient grouping, numeric and categorical feature definitions.
- [`normalization.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/normalization.yaml): Scaler algorithms (RobustScaler, StandardScaler) and categorical encoding schemes.
- [`imputation_registry.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/imputation_registry.yaml): Supported baseline imputation methods and default no-imputation policy.
- [`quality_integration.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/quality_integration.yaml): Quality threshold parameters, PISA sensitivity, and channel integration.
- [`sequence_outputs.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/preprocessing/sequence_outputs.yaml): Tensor dimensions, padding values, and format contracts across architectures.

---

## 4. Pipeline Execution Script

The complete pipeline is triggered deterministically via:
```powershell
$env:PYTHONPATH="src;."
py -3.12 scripts/preprocessing/run_preprocessing_pipeline.py
```

The execution produces:
1. Model-ready Parquet tables and NPZ tensor archives in [`data/model_ready/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/).
2. Master cryptographic manifest with SHA-256 hashes: [`data/model_ready/preprocessing_manifest.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/preprocessing_manifest.json).
3. Record reconciliation lineage summary: [`data/model_ready/preprocessing_summary.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/preprocessing_summary.json).
4. 12 publication-quality diagnostic plots in [`reports/figures/preprocessing/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/preprocessing/).
