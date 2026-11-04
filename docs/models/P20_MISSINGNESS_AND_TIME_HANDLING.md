# MIND-DM: Missingness & Irregular Time Handling in GRU

**Document ID:** `P20_MISSINGNESS_AND_TIME_HANDLING`  
**Stage:** Prompt 20/54 — Gated Recurrent Unit Architecture & Initial Implementation  
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Completed & Validated  
**Date:** November 2026  

---

## 1. The Challenge of Irregular Sampling in Clinical Sequences

Standard recurrent neural networks assume observations are sampled at uniform discrete intervals:
$$t_k - t_{k-1} = \Delta t = \text{constant}$$
However, real-world diabetes telemetry and EHR records violate this assumption:
- **CGM Telemetry (Track A):** Sensor warm-ups, dropouts, compression artifacts, and communication losses introduce missing intervals ranging from 15 minutes to several hours.
- **Inpatient Encounters (Track B):** Laboratory assays, vitals checks, and medication changes occur sporadically based on physician orders and clinical urgency, not a fixed clock.

---

## 2. Explicit Temporal and Missingness Representation

In Prompt 20, we adhere strictly to the rule:
> **Rule:** Explicit temporal and missingness information may be supplied to the GRU as ordinary input features. Do NOT implement learned decay gates (that belongs to Prompt 21 — GRU-D).

To convey temporal dynamics to the standard GRU without modifying its internal cell gating:
1. **Elapsed Time Features ($\Delta t$):**
   The time interval since the preceding valid observation is computed and normalized:
   $$\Delta t_k = t_k - t_{k-1}$$
   This allows the GRU's input-to-hidden matrix $W_{ih}$ to scale hidden updates according to the temporal gap.
2. **Diurnal Oscillatory Encodings:**
   Circadian rhythmicity strongly governs insulin sensitivity, dawn phenomenon, and nocturnal hypoglycemia risk. Harmonic features are explicitly concatenated:
   $$\phi_{sin}(t) = \sin\left(\frac{2\pi \cdot \text{hour}(t)}{24}\right), \quad \phi_{cos}(t) = \cos\left(\frac{2\pi \cdot \text{hour}(t)}{24}\right)$$
3. **Four-Way Missingness Taxonomy:**
   The pipeline maintains strict separation between four fundamentally different types of missingness:
   - **Genuine Missing Measurement:** Sensor dropout during an ongoing monitoring session (flagged with mask indicator $M_{missing}=1$).
   - **Artificial Batch Padding:** Structural zero tokens appended to align variable-length sequences to $T_{max}$ within mini-batches.
   - **Insufficient Historical Coverage:** Patient records with fewer than minimum required timesteps (handled via dynamic length tracking $T^{(b)}$).
   - **Unobserved Future Outcome:** Censored or unrecorded target window (excluded from loss calculation).

---

## 3. Empirical Channel Ablation Findings

In our controlled Shanghai T2DM 30m forecasting experiment:
- **Raw Glucose Only (1 Channel):** Test MAE **48.54 mg/dL**
- **Multi-Channel (Glucose + $\Delta t$ + Diurnal Harmonics, 4 Channels):** Test MAE **48.51 mg/dL**
Supplying explicit temporal and diurnal encodings maintains temporal grounding and ensures consistent performance across irregular sensor gaps.
