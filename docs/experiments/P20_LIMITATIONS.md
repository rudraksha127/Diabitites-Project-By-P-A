# MIND-DM: GRU Modeling Scientific Limitations & Scope Boundaries

**Document ID:** `P20_LIMITATIONS`  
**Stage:** Prompt 20/54 — Gated Recurrent Unit Architecture & Initial Implementation  
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Completed & Validated  
**Date:** November 2026  

---

## 1. Scientific & Methodological Limitations

1. **Autoregressive Glucose Lag on Sudden Excursions:**
   Autoregressive GRU models rely exclusively on historical glucose telemetry, observation intervals, and diurnal cycles. In the absence of concurrent carbohydrate meal logs or bolus insulin telemetry, rapid post-prandial spikes or sudden insulin-induced hypoglycemia cannot be causally anticipated until glycemic momentum begins to manifest.

2. **Rare Event Neural Gradient Starvation:**
   On highly imbalanced clinical event targets (e.g. `hypo_any_event_30m` with only 3 positive cases in the frozen test set), unregularized neural networks face severe gradient starvation. Tree-based models (CatBoost/LightGBM) maintain higher sample efficiency under extreme class imbalance.

3. **Absence of Learned Missingness Decay (Prompt 21 Scope):**
   Standard GRUs handle missingness via explicit input features ($\Delta t$, missing masks). They do not learn decay parameters inside the cell state transitions. When observation gaps become large (e.g. $>4$ hours), the hidden state does not decay toward an empirical baseline. This is addressed in **Prompt 21 — GRU-D**.

4. **Task B1 & B2 Inpatient Data Boundary:**
   The UCI 130-US Hospitals dataset lacks quarterly outpatient HbA1c surveillance data. Tasks B1 and B2 are properly audited as BLOCKED rather than fabricating synthetic clinical labels.

5. **Non-Deployment and Non-Alert Status:**
   All predicted outputs are raw numerical values and uncalibrated probabilities. They do not constitute automated treatment directives, insulin dosing recommendations, or standalone clinical alerts.
