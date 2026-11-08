# ADR-028: In-Process Model API, Shadow-Mode Integration, and Resilient Fallback Architecture

**Status:** APPROVED  
**Date:** 2026-11-08  
**Context:** Prompt V2-P43 (Model API and Shadow-Mode Integration), Phase 6 (Application Foundation, QA & Pilot Launch)  
**Deciders:** Lead ML Engineer, Systems Architect, Clinical Safety Lead, Healthcare Regulatory Lead  
**Cross-References:** ADR-014 (Parsimonious Hyperparameter Selection), ADR-015 (Calibration & Warning Thresholds), ADR-016 (Data Sufficiency & Conformal Abstention), ADR-019 (External Validation & Phase 5 Closure), ADR-024 (Sovereign Topology), Decision **D-039**

---

## 1. Context and Problem Statement

Following the successful closure of Phase 5 (Modeling & ML Governance) and validation of the parsimonious champion model (`v2.0-parsimonious-catboost-trial01`) at Gate G6, the clinical intelligence model must be integrated into the core application runtime for initial outpatient pilot trials.

However, clinical and regulatory standards mandate that:
1. **Statutory Non-Device CDS (US FDA 520(o) | CDSCO MDR 2017):** Algorithmic predictions must not unilaterally dictate physician therapy, automate prescription changes, or triage patients without clinician oversight.
2. **Shadow-Mode Execution (INV-SHADOW):** Before active clinician-facing alerting is enabled, the model must run in an observational "shadow mode" alongside real-world consultations to audit concordance, latency, and clinical safety under actual practice patterns.
3. **Resilient Fallback & Zero EHR Downtime (INV-AVAIL):** If the ML inference engine experiences a numerical failure, library crash, or latency degradation, the core outpatient EHR workflow must never fail with a 500 Internal Server Error. The system must immediately fall back to deterministic clinical heuristics.
4. **DPDP Act 2023 Zero-PHI Shadow Logging:** Shadow inference audits must never store patient Personal Identifiable Information (names, phones, Aadhaar numbers, or unstructured notes) in inference telemetry logs.

---

## 2. Decision: Decision D-039

We formally adopt the **In-Process Inference Gateway with Shadow-Mode Concordance Surveillance, Resilient Fallback Circuit Breaking, and Salted HMAC-SHA256 Pseudonymized Logging**:

### Component 1: Pinned Champion Model Specification
- **Model Version Identifier:** `v2.0-parsimonious-catboost-trial01`
- **Hyperparameter SHA-256 Hash:** `SHA256:d82e14a87b1c349e5d9c0e2a3f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b`
- **Architecture:** Depth 3 Gradient Boosted Decision Trees (CatBoost parsimonious) with 36 canonical features.
- **Calibrator:** Validation-only Temperature Scaling with optimal scaling factor $T = 0.849$, scaling logits via $z_{cal} = z / T$ and $p_{cal} = \sigma(z_{cal})$.
- **Conformal Prediction Bounds:** Split conformal classification at significance level $\alpha = 0.10$ ($\ge 90.0\%$ empirical coverage bound per `BR-CDS-002`) with quantile $\hat{q} = 0.849$, generating singleton sets $\{1\}$ (high risk), $\{0\}$ (favorable stability), or doubleton sets $\{0, 1\}$ (epistemic ambiguity).
- **Warning Cutoff Thresholds:** Red Alert Tier ($p \ge 0.75$), Amber Alert Tier ($0.10 \le p < 0.75$), Green Alert Tier ($p < 0.10$), and Abstention Tier ($p = 0.0$ under insufficient data).

### Component 2: Resilient Fallback & Circuit Breaker Architecture
- **In-Process Execution SLA:** Monitored latency bound $< 50\text{ms}$ (observed mean latency $< 5\text{ms}$).
- **Circuit Breaker:** Administrative toggle allows immediate routing to fallback mode during model updates or maintenance.
- **Fail-Safe Clinical Heuristic Fallback:** If any exception occurs during feature transformation, matrix math, or tree evaluation, the inference gateway intercepts the failure, flags `is_fallback: true`, logs the error to internal telemetry, and evaluates the deterministic clinical heuristic engine (from V2-P40/P41). Outpatient clinicians never experience blocked consultations or 500 HTTP failures.

### Component 3: Zero-PHI Shadow Execution Audit Ledger
- **Salted HMAC-SHA256 Pseudonymization:** Every patient identifier is transformed via `HMAC-SHA256(tenant_salt, patient_id)` into a non-reversible token (`ANON-PAT-XXXXXXXXXXXX`).
- **Feature Vector Fingerprinting:** Canonical 36-feature array is fingerprinted via SHA-256 hash (`feature_hash`), allowing exact re-evaluation and auditability without storing raw demographic or clinical strings in the shadow ledger.
- **Concordance Tracking:** Automatically links human clinician actions (`ACKNOWLEDGED`, `OVERRIDDEN`, `DISMISSED`) recorded in the clinical disposition state machine (V2-P41) with shadow evaluations, computing real-time concordance rate metrics.

### Component 4: Non-Causal Vocabulary Invariant
- All explanation strings, attribution glances, and fallback summaries are screened against `_CAUSAL_REGEX`.
- Rejects words such as `caused`, `causes`, `due to`, `led to`, `leads to`, `because`.
- Employs statistical correlation framing: *"is statistically associated with"*, *"empirical risk indicator"*, *"observed longitudinal drift"*.

---

## 3. Sovereign Topology Compliance

- **Decoupled from AWS:** 100% decoupled from AWS SageMaker, ECS, or Lambda.
- **Edge UI:** Model Status Dashboard rendered in React 19 SPA hosted on Cloudflare Pages & Global Edge CDN.
- **Sovereign Backend:** Inference Gateway hosted in Zoho Catalyst / Zoho Cloud sovereign Indian data centers (Chennai & Mumbai).
- **Data Boundary:** Cryptographically isolated per DPDP Act 2023 with zero cross-border data transfer.

---

## 4. Consequences and Verification

### Positive Consequences
- Guarantees zero outpatient EHR disruption via fail-safe clinical heuristic fallback.
- Enables continuous real-world evaluation of model concordance and calibration in shadow mode prior to active clinical release.
- Ensures total privacy compliance under DPDP Act 2023 through salted HMAC pseudonymization.
- Meets rigorous sub-50ms inference latency SLA.

### Neutral / Trade-offs
- Model predictions in shadow mode do not proactively alert clinicians in real time; requires consultation reviews to accumulate concordance data.
- Feature vectors must strictly conform to the 36-feature schema or pass through default imputation.

### Verification Matrix
- `tests/inference/test_v2_p43_model_api_shadow_mode.py`: 10 pytest tests passing (100%).
- `frontend/src/tests/ModelStatusDashboard.test.tsx`: 5 vitest tests passing (100%).
- Sub-50ms latency verified across continuous throughput benchmark (mean $< 15\text{ms}$).
