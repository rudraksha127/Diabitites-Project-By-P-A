# MIND-DM — Prompt 14: Model-Specific Input Adapters Architecture

## 1. Overview & Architectural Role

Downstream model architectures in MIND-DM (Prompt 15+) span tree-based algorithms (LightGBM, XGBoost), recurrent neural networks (LSTM, GRU), decay-based architectures (GRU-D), continuous transformers, and event-based sequence networks. 

The [`adapters`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/) package decouples preprocessing from model architectures, allowing any approved algorithm to consume canonical data without custom transformation code.

---

## 2. Adapter Specification Matrix

| Adapter Class | Target Architecture | Primary Tensor / Output | Output Dimension | Key Features & Invariants |
| :--- | :--- | :--- | :--- | :--- |
| [`TabularMLAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/tabular_ml.py) | LightGBM, XGBoost, Random Forest | 2D Parquet Matrix | $[N, D_{\text{feat}}]$ | Summary CGM metrics (TIR, TBR, TAR, CV) + one-hot EHR features + missing indicators |
| [`LSTMMUSequenceAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/lstm_gru.py) | Standard LSTM, Bidirectional GRU | 3D Padded Tensors | $[B, W, D]$ | Zero-padded sequences, `pad_mask` (bool), `seq_mask` (float), sequence length array |
| [`MissingnessAwareAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/missingness_aware.py) | GRU-D, Decay Networks | 5-Tuple Tensors $(X, M, \Delta, S, Q)$ | Each $[B, W, 1]$ | Carries observation mask $M$, step delta $\Delta$, variable decay $S$, quality score $Q$ |
| [`TransformerSequenceAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/transformer.py) | Temporal Transformers | Values + Continuous Positional Embeddings | $[B, W, 1]$ & $[B, W, D_{\text{temp}}]$ | Continuous sinusoidal embeddings for irregular time deltas + attention padding masks |
| [`EventBasedModelAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/event_based.py) | Event Stream / Clinical NLP | Integer Token Streams + Relative Offsets | $[B, L_{\text{tokens}}]$ | Asynchronous discrete medical events (`LAB_A1C`, `MED_INSULIN`) with day deltas |
| [`FixedGridModelAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/fixed_grid.py) | Fixed-Step Discrete Models | Regular 15-Minute Grid Vectors | $[B, W_{\text{grid}}]$ | Discrete 15-min regular bins with strict NaN preservation (zero artificial interpolation) |

---

## 3. Deep-Dive: Mathematical Formulations & Tensor Contracts

### 3.1 Tabular ML Adapter
Converts temporal sequence observations into static biomarker summaries:
- **TIR (Time In Range 70–180 mg/dL)**:
  $$\text{TIR} = \frac{1}{|V|} \sum_{v \in V} \mathbb{I}(70 \le v \le 180)$$
- **TBR (Time Below Range < 70 mg/dL)**:
  $$\text{TBR} = \frac{1}{|V|} \sum_{v \in V} \mathbb{I}(v < 70)$$
- **TAR (Time Above Range > 180 mg/dL)**:
  $$\text{TAR} = \frac{1}{|V|} \sum_{v \in V} \mathbb{I}(v > 180)$$
- **Coefficient of Variation (CV)**:
  $$\text{CV} = \frac{\sigma(V)}{\mu(V)} \times 100\%$$

### 3.2 GRU-D Missingness-Aware Adapter
Emits the formal 5-tuple required for temporal decay networks:
- $X \in \mathbb{R}^{B \times W \times 1}$: Observation vector containing measured values or zero where unobserved.
- $M \in \{0, 1\}^{B \times W \times 1}$: Binary observation mask ($1$ if observed, $0$ if missing).
- $\Delta \in \mathbb{R}_{\ge 0}^{B \times W \times 1}$: Step-to-step time delta in minutes ($\Delta t_i = t_i - t_{i-1}$).
- $S \in \mathbb{R}_{\ge 0}^{B \times W \times 1}$: Continuous elapsed time since the last valid biological observation of this variable.
- $Q \in [0, 1]^{B \times W \times 1}$: Continuous clinical reliability score assessing sensor stability.

### 3.3 Transformer Sequence Adapter
Accommodates continuous irregular time deltas without regular resampling by generating multi-frequency sinusoidal temporal embeddings:
$$\text{TE}_{(t, 2i)} = \sin\left(\frac{t}{10000^{2i/d}}\right), \quad \text{TE}_{(t, 2i+1)} = \cos\left(\frac{t}{10000^{2i/d}}\right)$$

### 3.4 Fixed-Grid Model Adapter
Discretizes irregular series into 15-minute uniform slots:
$$\text{slot}_k = [t_{\text{start}} + k \cdot 15\,\text{min}, t_{\text{start}} + (k+1) \cdot 15\,\text{min})$$
- If no reading is observed in $\text{slot}_k$, the value is recorded as `NaN` and $M_k = 0.0$.
- No synthetic interpolation is applied, adhering strictly to the **Non-Destructive Missingness Invariant**.
