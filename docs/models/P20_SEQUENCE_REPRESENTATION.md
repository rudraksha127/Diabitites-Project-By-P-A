# MIND-DM: Sequence Representation & Padding Architecture

**Document ID:** `P20_SEQUENCE_REPRESENTATION`  
**Stage:** Prompt 20/54 — Gated Recurrent Unit Architecture & Initial Implementation  
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Completed & Validated  
**Date:** November 2026  

---

## 1. Sequence Tensor Representation

All temporal sequences ingested by MIND-DM recurrent models conform to strict 3D tensor specifications:
$$\mathbf{X} \in \mathbb{R}^{B \times T_{max} \times D}$$
Where:
- $B$ is the batch size (e.g. 32 for Track A, 64 for Track B).
- $T_{max}$ is the maximum lookback sequence length in the batch (e.g. 96 timesteps for a 24-hour CGM lookback window at 15-minute resolution).
- $D$ is the input feature dimension ($D=4$ for Track A multi-channel, $D=1$ for raw glucose ablation, $D=35$ for Track B Model A, $D=58$ for Track B Model B).

Accompanied by a 1D sequence length tensor:
$$\mathbf{L} = [T^{(1)}, T^{(2)}, \dots, T^{(B)}]^\top \in \mathbb{N}^B \quad \text{where } 1 \le T^{(b)} \le T_{max}$$

---

## 2. Padding and Masking Protocols

To process variable-length patient histories without artificial imputation or cross-patient contamination:
1. **Left-Alignment with Right-Padding:**
   Observations are placed chronologically from $t=0$ to $t=T^{(b)}-1$. Positions $t \ge T^{(b)}$ are padded with floating-point zeros:
   $$X^{(b)}_{t, d} = 0 \quad \forall t \ge T^{(b)}$$
2. **Boolean Padding Mask ($\mathbf{M}_{pad}$):**
   $$M^{(b)}_{t} = \begin{cases} \text{False} & \text{if } t < T^{(b)} \ (\text{valid observation}) \\ \text{True} & \text{if } t \ge T^{(b)} \ (\text{padded null token}) \end{cases}$$
3. **Valid Terminal State Extraction:**
   Crucially, when extracting the sequence embedding for downstream prediction heads, the encoder bypasses the final slice $\mathbf{h}_{T_{max}-1}$ and directly retrieves the state at the patient's actual terminal observation:
   $$\mathbf{h}^{(b)}_{valid} = \mathbf{H}^{(b)}_{T^{(b)}-1, :}$$
   This mathematically guarantees that trailing padding zeros never dilute, corrupt, or alter the terminal physiological representation.

---

## 3. Patient Isolation and Causal Boundaries

- **Zero Cross-Patient Mixing:** Patient trajectories are never combined or concatenated across batch boundaries.
- **Strict As-of-Time Causal Indexing:** For any prediction made at reference timestamp $t_0$, input sequences contain observations recorded strictly at $t \le t_0$. Future observations in the target window $(t_0, t_0 + H]$ are strictly inaccessible to the encoder.
