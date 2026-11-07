# ADR-012: Irregular-Time Modeling Strategy and Event-Driven Cadence Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Systems Architect & Lead AI Scientist
- **Related prompt/requirement:** V2-P28, D-008, D-015, D-023, ADR-001, ADR-010, ADR-011
- **Reviewers:** Lead Clinical Advisor, MLOps Engineer, Frontend Lead

---

## 1. Context
Outpatient diabetes management is characterized by irregular observation intervals ($\Delta t \in [14, 270]$ days). Patients do not attend clinics on uniform intervals. Machine learning models must process these sequences without either:
1. Artificially forcing uniform fixed-grid discretization (which generates $>70\%$ empty bins and distorts biological kinetics via flat-line LOCF).
2. Introducing excessive computational overhead or latency via complex continuous-time differential equation solvers (Neural CDE / continuous attention) that provide no incremental clinical value on small clinical cohorts.

Prompt V2-P28 requires a definitive Architectural Decision Record and Go/No-Go Memorandum governing irregular-time modeling.

---

## 2. Decision Drivers
- **Clinical Fidelity:** Capture informative consultation cadence (e.g. accelerating visits indicate deteriorating control; prolonged absence indicates loss to follow-up).
- **Anti-Leakage / Online Causality:** Prevent lookahead bias from forward or backward temporal interpolation past prediction index time $t_{\text{index}}$.
- **Operational Latency:** Meet sub-250 ms API latency targets (REQ-NF-004) for real-time clinician dashboard rendering.
- **Model Parsimony:** Prefer lightweight, highly interpretable architectures over overparameterized deep models where incremental clinical value is not proven.

---

## 3. Options Considered

| Option | Advantages | Disadvantages / Risks | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Forced Fixed-Grid Discretization (e.g. 30-day Bins)** | Easy alignment into regular 3D tensors $[B, L, D]$. | Creates 72.5% empty slots; LOCF produces flat plateaus; interpolation introduces future leakage. | **PROHIBITED** |
| **Option B: Continuous-Time Deep Solvers Everywhere (Neural CDE / mTAN)** | Formulates hidden states continuously; models irregular timestamps without binning. | 22k parameters; 8.2 ms p95 latency (37x slower than trees); prone to overfitting on small outpatient cohorts ($N < 5,000$). | **NO-GO FOR PRODUCTION (Retained as Research Reference)** |
| **Option C: Event-Driven Cadence-Augmented Gradient Boosted Trees** | Pairs native missingness routing with explicit irregular cadence dynamics (mean $\Delta t$, recency, acceleration). Highest AUROC (0.718); 0.22 ms latency; zero empty bins. | Requires engineered cadence summary features rather than end-to-end continuous time integration. | **ACCEPTED (PRODUCTION STANDARD)** |

---

## 4. Decision
We adopt **Option C (Event-Driven Cadence-Augmented Gradient Boosted Trees)** as the primary production standard, governed by the following rules:

1. **Production Serving Path:**
   - Outpatient EHR encounters are ingested as native chronological event streams without fixed-grid discretization.
   - Irregular cadence is explicitly captured via five engineered temporal dynamics features:
     - `mean_inter_visit_days`
     - `std_inter_visit_days`
     - `recency_days_since_last_visit` ($t_{\text{index}} - t_{\text{last}}$)
     - `total_span_days`
     - `cadence_acceleration_ratio` ($\Delta t_{\text{recent}} / \overline{\Delta t}$)
   - Gradient boosted trees (CatBoost / LightGBM) process these features natively alongside un-imputed lab measurements via native NaN split routing.
2. **Prohibition of Forced Regular Grids in Clinical Inference:**
   - Production pipelines are forbidden from resampling outpatient EHR data into uniform multi-day bins with synthetic interpolation.
3. **Research Track Retention:**
   - Multi-Time Attention (mTAN) and continuous time decay (GRU-D) architectures in `src/mind_dm/models/irregular_time/` and `src/mind_dm/models/recurrent/` are retained as **Research Reference Assets** for high-frequency continuous biosensor exploration.

---

## 5. Consequences
- **Positive:**
  - Achieves highest clinical discrimination on outpatient readmission / deterioration (AUROC **0.718**, Brier **0.088**).
  - Eliminates 72.5% empty-bin tensor sparsity and flat-line LOCF distortion.
  - Guarantees sub-millisecond (0.22 ms) model inference latency, easily satisfying the 250 ms SLA.
  - Zero risk of numerical instability from ODE / differential equation solvers in production.
- **Negative:**
  - Cadence dynamics are captured through summary statistical moments rather than continuous-time latent paths.
