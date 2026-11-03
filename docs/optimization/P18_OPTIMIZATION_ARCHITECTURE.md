# P18: Hyperparameter Optimization Architecture & Systems Design

## 1. Executive Summary & Architectural Scope
Prompt 18 systematically optimizes the hyperparameters of advanced gradient boosting models (XGBoost, CatBoost, LightGBM) established in P17 across continuous glucose monitoring (Track A) and inpatient clinical EHR domains (Track B). The primary architecture objective is establishing a reproducible, leakage-free, persistent, and resource-bounded optimization engine that operates strictly within the frozen data partitions established in P08.

```
       [ P08 Frozen Partitions ]
                   │
      ┌────────────┴────────────┐
      ▼                         ▼
 [ Training Set ]       [ Validation Set ]       [ Test Set (FROZEN) ]
      │                         │                         │
      │   (Model Fitting &      │   (Loss Evaluation &    │
      │    Internal Stopping)   │    Early Pruning)       │
      ▼                         ▼                         │
┌───────────────────────────────────────┐                 │
│         Optuna Optimization Core       │                 │
│  - TPESampler with Fixed Seeds (42)   │                 │
│  - MedianPruner / Patience Monitors   │                 │
│  - SQLite RDB Persistent Storage      │                 │
│  - Bounded Search Space Contracts     │                 │
└──────────────────┬────────────────────┘                 │
                   │                                      │
                   ▼                                      │
       [ Model Selection Policy ]                         │
       - Validation Objective Optimization                │
       - Generalization Gap Filtering                     │
       - Clarke Error Grid Clinical Safety Gate           │
       - SHA-256 Configuration Fingerprinting             │
                   │                                      │
                   ▼                                      │
       [ Best Selected Configuration ]                    │
                   │                                      │
                   └──────────────────┬───────────────────┘
                                      ▼
                        [ Final Test Evaluation (1-Shot) ]
```

## 2. Component Decomposition & Interfaces

The optimization system is organized into decoupled, modular components located under `src/mind_dm/optimization/` and mirrored in `src/optimization/`:

### 2.1 Search Space Engine (`search_spaces.py`)
- Defines domain-grounded parameter boundaries for XGBoost, CatBoost, and LightGBM.
- Distinguishes log-uniform distributions (for learning rates, regularization parameters $\alpha, \lambda$) from integer/uniform distributions (for tree depths, leaves, iterations).
- Integrates deterministic parameter contracts preventing runaway combinatorial explosion or deep-tree overfitting.

### 2.2 Objective Function Factories (`objective_factory.py`)
- `create_regression_objective()`: Returns an Optuna-compatible callable evaluating validation MAE and tracking train-validation generalization gaps without leaking validation data into gradient calculations.
- `create_classification_objective()`: Returns a callable evaluating validation AUROC or AUPRC with stratified data handling and class imbalance mitigation (`scale_pos_weight`, `pos_scale`).

### 2.3 Resource Monitor & Execution Guardrails (`resource_monitor.py`)
- Wall-clock trial and study timeout enforcement (`trial_timeout_seconds`, `study_timeout_seconds`).
- Memory usage tracking and active process monitoring preventing host exhaustion.
- Non-blocking early trial aborts on runaway latency or out-of-memory threshold crossing.

### 2.4 Pruning Strategies (`pruning.py`)
- Factory wrapping Optuna's pruning algorithms:
  - `MedianPruner`: Evaluates intermediate validation curves against trial percentiles to terminate unpromising configurations early.
  - `NopPruner`: Disables pruning when full epoch trajectories are required.

### 2.5 Study Management & Persistence (`study_manager.py`)
- Encapsulates Optuna study creation, retrieval, and SQLite transactional persistence (`sqlite:///artifacts/optimization/p18/study_summaries/optuna_p18.db`).
- Seamless study resumption: Experiments interrupted by host timeout or power event automatically resume from the last completed trial.
- Explicit database connection lifecycle management (`close()` method disposing SQLAlchemy pooled connections to avoid Windows file locks).

### 2.6 Model Selection Policy (`model_selection.py`)
- Strict separation of validation optimization and test verification.
- Validates that the best configuration does not exceed predefined generalization gap bounds ($\Delta_{\text{val-train}} \le \gamma \cdot \text{Loss}_{\text{val}}$).
- Verifies clinical safety constraints (e.g., Clarke Error Grid Zone A+B $\ge 95.0\%$).
- Generates 16-character SHA-256 configuration hashes guaranteeing deterministic reproducibility.

### 2.7 Isolated Test Evaluator (`final_test_evaluation.py`)
- Trains a final model instance using the selected configuration on the combined train+val or strictly train partition, and executes **exactly one inference pass** on the frozen test partition.
- Emits final test metrics, Clarke Error Grid distributions, Brier calibration scores, and AUROC/AUPRC.

## 3. Database Schema & Persistence Mechanics
Optuna stores all trial states, suggested parameters, user attributes, and intermediate values in an SQLite RDB schema:
- `studies`: Tracks study names, directions (`MINIMIZE`, `MAXIMIZE`).
- `trials`: Stores trial indices, start/end timestamps, states (`COMPLETE`, `PRUNED`, `FAIL`).
- `trial_params`: Normalizes suggested hyperparameter keys, float/int/categorical values.
- `trial_user_attrs`: Logs empirical generalization gaps, train loss, and fold metrics.

## 4. Hardware Independence & Reproducibility Guarantees
- Samplers configured with fixed random seeds (`seed=42`).
- Thread allocations pinned to deterministic core counts (`n_jobs=4`).
- Storage URLs resolve across POSIX and Windows operating systems.
