# MIND-DM: Gated Recurrent Unit (GRU) Architecture

**Document ID:** `P20_GRU_ARCHITECTURE`  
**Stage:** Prompt 20/54 — Gated Recurrent Unit Architecture & Initial Implementation  
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Completed & Validated  
**Date:** November 2026  

---

## 1. Executive Summary

This document specifies the mathematical foundation, structural contracts, and deep learning engineering design for the Gated Recurrent Unit (GRU) architecture implemented in Prompt 20 of the MIND-DM framework. 

Following the implementation of Long Short-Term Memory (LSTM) recurrent networks in Prompt 19, Prompt 20 introduces the GRU as a parameter-efficient, causal recurrent neural architecture. The GRU operates directly on irregularly sampled continuous glucose monitoring (CGM) and longitudinal clinical encounter sequences without future information leakage.

---

## 2. Mathematical Formulation

The standard Cho et al. (2014) GRU formulation unifies the cell state and hidden state into a single recurrent vector $h_t \in \mathbb{R}^{d_h}$, modulated by an update gate $z_t$ and a reset gate $r_t$. For input observation $x_t \in \mathbb{R}^{d_{in}}$ and previous hidden state $h_{t-1} \in \mathbb{R}^{d_h}$:

$$\begin{aligned}
r_t &= \sigma(W_{ir} x_t + b_{ir} + W_{hr} h_{t-1} + b_{hr}) \\
z_t &= \sigma(W_{iz} x_t + b_{iz} + W_{hz} h_{t-1} + b_{hz}) \\
n_t &= \tanh(W_{in} x_t + b_{in} + r_t \odot (W_{hn} h_{t-1} + b_{hn})) \\
h_t &= (1 - z_t) \odot n_t + z_t \odot h_{t-1}
\end{aligned}$$

Where:
- $r_t \in (0, 1)^{d_h}$ is the **reset gate**, governing how much of past memory to discard when computing candidate state $n_t$.
- $z_t \in (0, 1)^{d_h}$ is the **update gate**, governing the balance between retaining previous memory $h_{t-1}$ and adopting candidate update $n_t$.
- $n_t \in (-1, 1)^{d_h}$ is the **candidate hidden state**.
- $\sigma(\cdot)$ represents the standard sigmoid function, and $\odot$ represents the Hadamard (element-wise) product.
- All linear transformations are parameterized by weight matrices $W_{i*}, W_{h*}$ and biases $b_{i*}, b_{h*}$.

---

## 3. Structural Comparison: GRU vs LSTM

| Architectural Feature | LSTM (Prompt 19) | GRU (Prompt 20) | Scientific Implication |
| :--- | :--- | :--- | :--- |
| **Gating Mechanisms** | 4 gates ($i_t, f_t, o_t, g_t$) | 3 gates ($r_t, z_t, n_t$) | 25% theoretical parameter reduction |
| **Internal Memory State** | Distinct $c_t$ (cell) & $h_t$ (hidden) | Single $h_t$ (hidden state only) | Reduced memory footprint & caching overhead |
| **Recurrent Parameter Count** | $4 \cdot (d_{in} d_h + d_h^2 + 2 d_h)$ | $3 \cdot (d_{in} d_h + d_h^2 + 2 d_h)$ | Faster wall-clock throughput and CPU training |
| **Forget / Update Dynamics** | Independent input & forget gates | Coupled convex combination $(1 - z_t) \odot n_t + z_t \odot h_{t-1}$ | Enforces monotonic persistence vs update tradeoff |
| **Directionality** | Unidirectional strictly enforced | Unidirectional strictly enforced | Causal clinical forecasting; zero future leakage |

---

## 4. Architectural Components

The MIND-DM GRU architecture (`src/mind_dm/models/gru/`) consists of four decoupled components:

1. **`InputProjection` (`components/input_projection.py`):**
   - Projects arbitrary raw input dimension $d_{in}$ into intermediate projection dimension $d_p$.
   - Includes optional Layer Normalization and non-linear activation (ReLU / GELU / Tanh).
   - Stabilizes gradient flow when input channels have heterogeneous physical units.

2. **`GRUSequenceEncoder` (`components/sequence_encoder.py`):**
   - Wraps PyTorch's native `nn.GRU` with `batch_first=True` and `bidirectional=False`.
   - Weights initialized via Xavier uniform for input-to-hidden ($W_{ih}$) and Orthogonal initialization for hidden-to-hidden ($W_{hh}$).
   - Includes **padding-aware terminal state extraction**: uses valid sequence length vector $L = [T^{(1)}, \dots, T^{(B)}]$ to extract $h^{(b)}_{T^{(b)}-1}$, completely bypassing trailing zero-padding tokens.

3. **`RegressionHead` (`components/regression_head.py`):**
   - Linear or two-layer MLP projecting $h_T$ to continuous target value (e.g. glucose in mg/dL).

4. **`ClassificationHead` (`components/classification_head.py`):**
   - Projects $h_T$ to unnormalized log-odds (logits) for `BCEWithLogitsLoss`.
   - Accompanied by `.predict_proba()` method yielding calibrated sigmoid risk estimates in $[0, 1]$.

---

## 5. Invariants & Reliability Guardrails

1. **Unidirectional Recurrence Strictly Enforced:** Bidirectional GRUs are prohibited for prospective forecasting.
2. **Padding Token Immunity:** Terminal state extraction strictly indexes $T_{valid}-1$; padded null positions never influence predictions.
3. **Target Normalization Invariant:** Training partition mean and variance ($\mu_{train}, \sigma_{train}$) normalize regression targets during loss optimization; predictions are strictly inverted to mg/dL before clinical reporting.
4. **No Learned Decay Gates:** Decay gates belong to GRU-D (Prompt 21) and are not implemented here.
