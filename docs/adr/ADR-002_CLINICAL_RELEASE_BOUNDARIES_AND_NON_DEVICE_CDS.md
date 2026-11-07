# ADR-002: Clinical Release Boundaries, Research-to-Clinical Gates & Non-Device CDS Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Biomedical AI Engineer & Clinical Systems Architect
- **Related prompt/requirement:** V2-P03, D-006, D-014, REQ-SAFE-001
- **Reviewers:** Chief Medical Officer, Regulatory Counsel, Lead ML Scientist

---

## 1. Context
Deploying artificial intelligence models in clinical workflows introduces serious ethical, legal, and patient safety risks. If a predictive model provides autonomous recommendations or time-critical diagnostic alerts, it falls under strict Medical Device Software (SaMD) regulations (CDSCO Class B/C under MDR 2017; US FDA Class II 510(k)/De Novo; EU MDR Class IIa/IIb under Rule 11). Furthermore, premature clinical deployment of machine learning models trained on retrospective or synthetic cohorts can lead to clinical errors, over-reliance, and automation bias.

We must define unambiguous architectural boundaries that govern how models are developed, evaluated, gated, and displayed to clinicians.

---

## 2. Decision Drivers
- **Patient Safety:** Zero possibility of autonomous harm; prevention of inappropriate therapy escalation or missed hypoglycemia.
- **Clinician Autonomy:** The treating physician must retain 100% diagnostic and prescribing decision-making authority.
- **Regulatory Strategy:** Conformance to Non-Device Clinical Decision Support (CDS) criteria (US FDA Section 520(o)(1)(E) and CDSCO Medical Device Rules 2017 non-device interpretation).
- **Cognitive Hygiene:** Prevention of clinician alert fatigue by suppressing uncalibrated or high-variance predictions.
- **Scientific Integrity:** Absolute ban on promoting models without prospective calibration evidence on target populations.

---

## 3. Options Considered

| Option | Benefits | Costs / Risks | Evidence / Decision |
|:---|:---|:---|:---|
| **Option A: Autonomous Diagnostic & Prescribing SaMD** | Maximum technological scope; direct patient prescription output. | Extreme regulatory burden (multi-year clinical trials, Class C SaMD filing); massive medico-legal liability; complete rejection by Indian clinicians. | **REJECTED** |
| **Option B: Pure Static Electronic Health Record (EHR) Viewer** | Minimal regulatory oversight; simple implementation. | Fails to solve clinical inertia; does not provide medication intelligence or longitudinal risk anticipation; zero novelty. | **REJECTED** |
| **Option C: Tiered Non-Device CDS with Shadow-Mode Gated Promotion** | Provides high-value longitudinal timeline and medication ledger immediately; models remain in shadow-mode until calibrated; full transparency with conformal intervals; preserves 100% clinician authority. | Requires strict runtime guardrails, provenance auditing, and multi-tier promotion gates. | **ACCEPTED** |

---

## 4. Decision
We adopt **Option C** and establish four mandatory architectural gates for any model or clinical insight:

### 4.1 Four-Tier Operational Release Boundary

```
[Tier 0: Research Lab] ──> [Tier 1: Shadow Mode] ──> [Tier 2: Assistive CDS] ──> [Tier 3: Active Device (Gated)]
   (Offline Retrospective)     (Silent Live Ingestion)      (Clinician Timeline View)      (Requires CDSCO Clearance)
```

1. **Tier 0 (Research Mode):** Offline model training and validation on de-identified retrospective or synthetic datasets. Zero live clinical connection.
2. **Tier 1 (Shadow / Silent Mode):** Real-time ingestion of live clinic records where the model runs in the background. Predictions are logged into an audit database for calibration and drift analysis, but **NEVER rendered to the clinician UI**.
3. **Tier 2 (Assistive Non-Device CDS - Default Production Scope):**
   - Renders longitudinal laboratory timelines, 5-tier medication ledgers, and objective adherence indicators (PDC).
   - Displays statistical trajectory forecasts **only when** accompanied by calibrated conformal prediction intervals ($\ge 90\%$ marginal coverage) and explicit one-click provenance links back to source records.
   - Every UI view contains the statutory notice: *"Informational Decision Support Only. Treat the Patient, Not the Prediction."*
4. **Tier 3 (Active Diagnostic / Device Intervention):**
   - Autonomous dose titration, therapy prescription, or acute emergency triage.
   - **Architectural Status: HARD DISABLED IN CODEBASE.** Cannot be activated without formal regulatory approval (CDSCO Class B/C license) and signed CMO authorization.

### 4.2 Programmatic Enforcement Invariants
- The API response payload for clinical endpoints (`/api/v1/patients/{id}/timeline`) shall never contain a field named `recommendation` or `prescribe`.
- All predictive outputs must be serialized under the object `clinical_decision_support` with mandatory fields: `projected_interval`, `confidence_level`, `provenance_sources`, and `regulatory_disclaimer`.

---

## 5. Consequences
- **Positive:** Protects the platform from regulatory non-compliance; builds deep trust with clinical adopters; eliminates alert fatigue; establishes a clear pathway for scientific publications.
- **Negative:** Commercial marketing cannot claim "automated AI diagnosis" or "prescribing algorithms."
- **Operational:** Every pull request introducing a new model must pass automated leakage, calibration, and disclaimer presence tests.

---

## 6. Validation
- Tested via API contract tests asserting the presence of statutory disclaimers and the absence of directive prescribing fields in all response schemas (`tests/contracts/test_canonical_schemas.py`).
- Audited annually against ISO 14971 risk management standards.
