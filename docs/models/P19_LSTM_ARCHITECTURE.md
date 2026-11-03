# P19: Long Short-Term Memory (LSTM) Architecture & Systems Design

## 1. Executive Summary & Recurrent Modeling Scope

Prompt 19 introduces recurrent deep learning into the MIND-DM project following the statistical (P16) and gradient-boosted decision tree (P17/P18) baselines. The core architectural deliverable is a modular, mathematically rigorous, and leakage-free **Long Short-Term Memory (LSTM)** framework built on **PyTorch 2.15.0+cpu**.

```
INPUT SEQUENCE: X in R^{B x T x D}
      │
      ▼
INPUT FEATURE VALIDATION (Shape, NaN, Inf, Lengths)
      │
      ▼
INPUT PROJECTION (Linear + LayerNorm + ReLU + Dropout) [Optional]
      │
      ▼
UNIDIRECTIONAL LSTM ENCODER (Strictly Causal; Forget Bias = 1.0)
      │
      ▼
VARIABLE-LENGTH TERMINAL EXTRACTION: h_{T_valid - 1} in R^{B x H}
      │
      ▼
TASK-SPECIFIC OUTPUT HEAD:
      ├─► REGRESSION HEAD ──────► Continuous Prediction y_hat in R^B (Glucose / HbA1c)
      └─► CLASSIFICATION HEAD ──► Logits z in R^B ──► Sigmoid ──► Risk Prob p in [0, 1]
```

### Strict Boundary Invariants (Prompt 19)
- **Recurrent Architecture**: **LSTM only**. No Gated Recurrent Units (GRU; scheduled for P20), no decay-gated recurrent units (GRU-D; scheduled for P21), no Transformers (P23+), no Autoencoders, no ensemble stacking or super-learners.
- **Strictly Unidirectional**: Bidirectional recurrent passes are strictly prohibited for causal forward forecasting, as reverse passes leak future glycemic trends into preceding hidden states.
- **Padding Immunity**: Hidden state extraction is locked to the exact valid terminal position ($T_{\text{valid}} - 1$) for each patient sequence, guaranteeing that post-padded null tokens have zero impact on predictions.

---

## 2. Mathematical Formalism

Given a patient's historical observation sequence $X = [x_1, x_2, \dots, x_T]$ with $x_t \in \mathbb{R}^D$ recorded at timestamps $t \le t_0$, the LSTM recurrent transitions operate as:

$$\begin{aligned}
f_t &= \sigma\left(W_f x_t + U_f h_{t-1} + b_f\right) & \text{(Forget Gate)} \\
i_t &= \sigma\left(W_i x_t + U_i h_{t-1} + b_i\right) & \text{(Input Gate)} \\
\tilde{C}_t &= \tanh\left(W_c x_t + U_c h_{t-1} + b_c\right) & \text{(Candidate Cell State)} \\
C_t &= f_t \odot C_{t-1} + i_t \odot \tilde{C}_t & \text{(Cell State Memory Update)} \\
o_t &= \sigma\left(W_o x_t + U_o h_{t-1} + b_o\right) & \text{(Output Gate)} \\
h_t &= o_t \odot \tanh(C_t) & \text{(Hidden State Representation)}
\end{aligned}$$

Where:
- $\sigma(z) = \frac{1}{1 + e^{-z}}$ denotes the sigmoid gating activation.
- $\odot$ denotes element-wise Hadamard multiplication.
- $W \in \mathbb{R}^{4H \times D}$ and $U \in \mathbb{R}^{4H \times H}$ are input and recurrent weight matrices.
- The forget gate bias $b_f$ is initialized to $+1.0$ at model instantiation to prevent gradient vanishing through temporal sequences during initial training epochs.

---

## 3. Component Decomposition & Interfaces

The recurrent codebase is implemented under `src/mind_dm/models/lstm/` and mirrored in `src/models/lstm/`:

### 3.1 Input Projection Layer (`components/input_projection.py`)
- Maps heterogeneous raw input channels ($D=4$ in Track A, $D=70$ in Track B) into a projected intermediate representation.
- Applies Layer Normalization, non-linear activation (ReLU/GELU), and regularization dropout before recurrent injection.

### 3.2 Unidirectional LSTM Sequence Encoder (`components/sequence_encoder.py`)
- Executes the recurrent unrolling over variable-length inputs.
- Supports both standard padded batches and PyTorch packed sequences via `pack_padded_sequence` and `pad_packed_sequence`.
- Extracts the terminal hidden vector corresponding strictly to the valid historical length:
  $$\mathbf{h}_{\text{term}}^{(i)} = \mathbf{H}^{(i)}\left[T_{\text{valid}}^{(i)} - 1, :\right]$$

### 3.3 Task-Specific Prediction Heads
- **`RegressionHead` (`components/regression_head.py`)**: Maps $\mathbf{h}_{\text{term}} \in \mathbb{R}^H \to \hat{y} \in \mathbb{R}$. Supports multi-layer non-linear output projection with dropout.
- **`ClassificationHead` (`components/classification_head.py`)**: Maps $\mathbf{h}_{\text{term}} \in \mathbb{R}^H \to z \in \mathbb{R}$ (raw logits). Implements `predict_proba()` applying sigmoid activation to yield well-calibrated posterior probabilities.

### 3.4 Model Factory (`lstm_factory.py`)
- Instantiates configured `LSTMRegressor` or `LSTMClassifier` instances from declarative YAML configurations, enforcing input dimension and structural validation contracts.
