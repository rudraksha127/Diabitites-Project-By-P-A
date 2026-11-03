# P19: Training Protocol, Anti-Leakage Invariants & Reproducibility Standards

## 1. Experimental Training Pipeline Design

The recurrent training pipeline (`src/mind_dm/training/lstm_trainer.py`) implements a reproducible, leakage-free PyTorch workflow:

```
[ Train Partition ] ──► Compute mu_train, sigma_train ──► Normalize Targets
         │
         ▼
[ Mini-Batch DataLoader ] ──► Sequence Collate with Length Bucketing
         │
         ▼
[ Forward Pass ] ──► Causal LSTM Encoding ──► Extract Terminal Hidden State
         │
         ▼
[ Loss Calculation ] ──► Smooth L1 Loss (Huber) / BCEWithLogitsLoss
         │
         ▼
[ Backward Pass ] ──► Gradient Clipping (max_norm = 1.0) ──► AdamW Optimizer Step
         │
         ▼
[ Validation Loop ] ──► Evaluate Val Loss ──► Early Stopping Monitor (Patience = 8)
         │
         ▼
[ Best Checkpoint ] ──► Restore Best Weights ──► Atomic Serialization (.pt + .json)
```

---

## 2. Training Hyperparameter Specifications

| Hyperparameter | Configuration Value | Rationale / Guardrail |
| :--- | :---: | :--- |
| **Optimizer** | `AdamW` | Decouples weight decay from gradient updates for superior recurrent regularization. |
| **Learning Rate ($\eta$)** | $1 \times 10^{-3}$ ($0.001$) | Standard conservative step size preventing oscillatory loss spikes. |
| **Weight Decay ($\lambda$)** | $1 \times 10^{-4}$ ($0.0001$) | $L_2$ weight regularization penalizing large recurrent matrix norms. |
| **Gradient Clipping** | $\text{max\_norm} = 1.0$ | Strict bound preventing gradient explosion during long temporal sequence unrolling. |
| **Batch Size** | $32$ (Track A), $64$ (Track B) | Balances stochastic gradient noise against memory throughput. |
| **Epoch Ceiling** | $25 - 35$ epochs | Sufficient for asymptotic convergence under early stopping. |
| **Early Stopping** | `Patience = 8`, `mode = min` | Halts training upon validation loss stagnation and restores optimal weights. |
| **Loss (Regression)** | `SmoothL1Loss` (Huber, $\delta=1.0$) | Robust against extreme sensor calibration spikes. |
| **Loss (Classification)** | `BCEWithLogitsLoss` | Numerically stable binary cross-entropy combining sigmoid with log-loss. |

---

## 3. Anti-Leakage Invariants & Target Normalization Protocol

### 3.1 Strict Patient-Level Split Isolation
- Patient identifiers across Train, Validation, and Test partitions are mutually exclusive:
  $$\mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{val}} = \emptyset, \quad \mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{test}} = \emptyset, \quad \mathcal{P}_{\text{val}} \cap \mathcal{P}_{\text{test}} = \emptyset$$
- Verified deterministically by automated test `tests/lstm/test_data_leakage_and_isolation.py`.

### 3.2 Training-Partition Target Normalization
Because raw blood glucose measurements span wide ranges ($\sim 60 - 450$ mg/dL), training unnormalized neural regression networks results in massive gradient updates that destabilize hidden states.
MIND-DM enforces a **Strict Training-Only Target Scaling Protocol**:
1. Calculate target mean and standard deviation **strictly on the Training partition**:
   $$\mu_{\text{train}} = \frac{1}{N_{\text{tr}}} \sum_{i=1}^{N_{\text{tr}}} y_i^{(\text{tr})}, \quad \sigma_{\text{train}} = \sqrt{\frac{1}{N_{\text{tr}}} \sum_{i=1}^{N_{\text{tr}}} \left(y_i^{(\text{tr})} - \mu_{\text{train}}\right)^2}$$
2. Scale targets during training and validation:
   $$y_i^{(\text{norm})} = \frac{y_i - \mu_{\text{train}}}{\sigma_{\text{train}}}$$
3. After the frozen test partition is evaluated, invert scaling to compute actual clinical metrics:
   $$\hat{y}_i^{(\text{raw})} = \hat{y}_i^{(\text{norm})} \cdot \sigma_{\text{train}} + \mu_{\text{train}}$$
4. Validation and test targets are **never** used to compute scaling parameters.

### 3.3 As-Of-Time Temporal Horizon Enforcement
- Every historical sequence satisfies $t_{\text{obs}} \le t_0$, where $t_0$ is the prediction index time.
- Target windows $[t_0 + H_1, t_0 + H_2]$ are strictly excluded from sequence construction.
