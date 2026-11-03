# MIND-DM — Prompt 14: Signal Quality Intelligence Integration Specification

## 1. Overview & Research Rationalization

The signal quality intelligence engine developed in **Prompt 13** provides continuous assessments of sensor reliability, transient noise, and nocturnal sensor compression artifacts. 

In Prompt 14, these quality intelligence signals are integrated directly into model-ready sequence tensors and tabular summaries as **first-class conditioning channels**.

---

## 2. Non-Mutative Quality Philosophy

A critical ethical and clinical imperative governs signal quality integration:

> **Signal quality annotations must never silently erase or overwrite clinical observations.**

If a nocturnal reading drops rapidly to 45 mg/dL with suspected pressure-induced compression (PISA), the value **must remain 45 mg/dL**. Replacing suspected artifacts with synthetic values risks missing true acute nocturnal hypoglycemia, introducing catastrophic clinical liability. 

Instead, the model is provided with:
1. The **exact recorded physiological measurement** ($X$).
2. The **continuous reliability weight** ($Q \in [0, 1]$).
3. The **specific artifact classification flags** (e.g., `is_pisa_candidate`, `is_rate_of_change_anomaly`).

Downstream models can leverage $Q$ as an attention mask, a loss attenuation factor, or an explicit conditioning feature.

---

## 3. Integrated Quality Artifacts

### 3.1 Continuous Quality Score ($Q$)
A composite confidence metric bounded in $[0.0, 1.0]$:
- $Q = 1.0$: Pristine, stable sensor reading within biophysical rate-of-change boundaries.
- $Q \in [0.5, 0.8]$: High rate of change, elevated noise, or minor trajectory deviation.
- $Q \le 0.4$: Suspected mechanical compression (PISA), sensor initialization warmup period, or uncalibrated plateau.

### 3.2 Pressure-Induced Sensor Attenuation (PISA) Indicator
- Detected via rapid negative descent without meal or insulin triggers, followed by rapid recovery upon pressure release.
- Exported as a boolean flag `is_pisa_candidate` and incorporated into tabular feature matrices.

### 3.3 Rate of Change (RoC) Bounds
- Threshold: $|\Delta G / \Delta t| > 5.0$ mg/dL/min.
- Physiological impossibility threshold: flags steep instantaneous step functions indicative of electronic disconnection or sensor rebooting.

---

## 4. Multi-Architecture Quality Dispatch

In the generated model-ready artifacts:
- **Tabular ML**: Represented as `mean_quality_score` across each 24h window.
- **GRU-D Sequences**: Emitted as tensor channel $Q$ alongside $(X, M, \Delta, S)$.
- **Transformer Sequences**: Incorporated into multi-channel input tokens or used as attention re-weighting masks.
