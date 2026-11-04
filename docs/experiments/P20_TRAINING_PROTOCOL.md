# MIND-DM: GRU Training Protocol & Numerical Stability

**Document ID:** `P20_TRAINING_PROTOCOL`  
**Stage:** Prompt 20/54 — Gated Recurrent Unit Architecture & Initial Implementation  
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Completed & Validated  
**Date:** November 2026  

---

## 1. Training Protocol Overview

The training pipeline for the GRU architecture (`src/mind_dm/training/gru_trainer.py`) enforces strict reproducibility, gradient stability, and anti-leakage invariants.

---

## 2. Loss Functions and Optimization Strategy

1. **Continuous Regression Tasks (Track A & Track B Synthetic):**
   - **Loss Function:** Huber Loss (`SmoothL1Loss(beta=1.0)`):
     $$L_{\delta}(y, \hat{y}) = \begin{cases} \frac{1}{2}(y - \hat{y})^2 & \text{if } |y - \hat{y}| \le 1.0 \\ |y - \hat{y}| - \frac{1}{2} & \text{otherwise} \end{cases}$$
   - **Clinical Rationale:** Huber loss provides quadratic convergence near zero error while offering robust linear penalization against sensor noise spikes and large physiological excursions, preventing catastrophic gradient disruption.

2. **Binary Risk Classification Tasks (Track A & Track B Inpatient):**
   - **Loss Function:** Binary Cross-Entropy with Logits (`BCEWithLogitsLoss`):
     $$\mathcal{L} = -\frac{1}{N} \sum_{i=1}^N \left[ w_{pos} \cdot y_i \log \sigma(\hat{z}_i) + (1 - y_i) \log(1 - \sigma(\hat{z}_i)) \right]$$
   - **Positive Class Weighting:** Strictly derived from the training partition:
     $$w_{pos} = \min\left( \frac{N_{neg, train}}{N_{pos, train}}, 10.0 \right)$$
   - Clipping at 10.0 prevents severe gradient divergence on extremely rare events.

3. **Optimizer Configuration:**
   - **Optimizer:** AdamW (Loshchilov & Hutter, 2019) with decoupled weight decay ($10^{-4}$).
   - **Base Learning Rate:** $\eta = 10^{-3}$.
   - **Batch Sizes:** 32 for Track A (CGM), 64 for Track B (tabular encounters).

---

## 3. Stability Guardrails: Gradient Clipping and Early Stopping

1. **Gradient Norm Clipping:**
   - All gradients are clipped to a maximum $L_2$ norm of $1.0$:
     $$g \leftarrow g \cdot \frac{1.0}{\max(1.0, \|g\|_2)}$$
   - As documented in `reports/figures/gru/p20_fig11_gradient_norms_training_stability.png`, average gradient norms remained smoothly bounded between 0.15 and 0.65 throughout all training epochs, confirming complete numerical stability without vanishing or exploding gradients.

2. **Validation Patience & Best-Checkpoint Restoration:**
   - Early stopping monitors validation loss with a patience window of 6 to 8 epochs.
   - Upon trigger or epoch completion, the `EarlyStopping` hook restores the exact model weights that achieved the global minimum validation loss (`best_val_loss`), ensuring that the final evaluated model never suffers from late-epoch overfitting.

---

## 4. Hardware Environment & Determinism

- **Platform:** Windows x86_64, Python 3.12, PyTorch 2.15.0+cpu.
- **Random Seed:** Global seed fixed to `42` (`torch.manual_seed(42)`, `np.random.seed(42)`).
- **Execution Mode:** CPU multi-threaded execution (31.2 seconds for the full 13-experiment benchmark suite).
