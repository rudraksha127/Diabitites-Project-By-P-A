# Final Product Strategy — MIND-DM

**Decision:** Conditional GO for discovery, data feasibility and workflow-first product development. Not a clinical deployment approval or evidence of product-market fit.

## Product thesis
Position MIND-DM as a **clinician-first longitudinal diabetes-care intelligence layer**, initially for adult T2DM follow-up. Consolidate glycaemic measurements, lab history, documented regimen events, available adherence evidence and source quality into one coherent timeline. The first value proposition is less fragmented pre-visit review and clearer longitudinal context. Predictive risk indicators are a later, evidence-gated capability.

Do not position it as another consumer glucose tracker, diabetes reversal/coaching programme, CGM hardware ecosystem, generic AI doctor or complete hospital EMR replacement.

## Customer and user hypothesis
- Geography: India-first (recommendation, not exclusive or final).
- Initial buyers: independent/mid-sized diabetology or endocrinology clinics and hospital diabetes departments.
- Daily users: RMPs/clinicians, authorised care coordinators and clinic administrators.
- Patient role: contribute/confirm records and view allowed information only if research validates a patient-side experience.
- Research/data role: authorised research staff in a segregated permission scope.

Customer discovery must verify recurring pain, data access, budget and willingness to adopt another workflow.

## Precise problem
At follow-up, clinicians may reconstruct what happened between visits from laboratory reports, glucose readings, prescriptions, medication changes, notes and patient-reported adherence. These records may be fragmented, irregular, duplicated, incomplete or inconsistently timed. MIND-DM should make trajectory, treatment context, missing evidence and provenance visible without implying records are more complete than they are.

## Market rationale and difficulty
IDF Diabetes Atlas 2025 estimates ~89.8m adults with diabetes in India in 2024 and ~156.7m by 2050. This is epidemiological burden, not the addressable MIND-DM market or paying customer count. RSSDI–Koita's 2024 survey of 350+ members reports under 40% using clinic management systems and under 10% telemedicine, alongside interest in CGM integration, patient apps, decision support and analytics. This shows potential digital workflow gap, but also adoption/training/integration challenges; it does not prove willingness to pay.

Existing products already offer connected glucose devices, CGM analytics, coaching, consultation, reports and clinician dashboards. Do not claim “no competitor does this.” The differentiator must be a validated workflow and evidence-backed medication-aware longitudinal view.

## Initial product wedge — workflow-first
1. Organisation and authorised user setup.
2. Patient registry and longitudinal profile.
3. Secure source-document and structured-record import.
4. Clinical measurement timeline with original/normalised units, timestamps and source provenance.
5. Medication-event ledger separating order/prescription, administration, dispensing/refill, self-report and verified ingestion evidence.
6. Data-quality and data-sufficiency indicators.
7. Clinician review queue, pre-visit summary and documented acknowledgement/notes.
8. Audit trail, export and operational reporting.

This workflow can be tested before predictive models are ready. MIND-DM is not a replacement for an existing EHR; plan for interoperability/export.

## AI roadmap
- **Track B (primary):** adult T2DM longitudinal glycaemic-deterioration prediction, only if data contain timestamped glycaemic outcomes, medication events and sufficient follow-up.
- **Track A (separate R&D):** CGM high-frequency time-series forecasting/robustness. Keep population, targets, horizons and metrics separate; do not indiscriminately mix T1D and T2D.
- Candidate method: combine clinical values, missingness/observation process, elapsed time, provenance/reliability and time-stamped medication events; evaluate reliability-aware/abstention components incrementally.
- Baselines first: simple clinical/statistical, regression/survival where appropriate, CatBoost/XGBoost/LightGBM, simple imputation, then selected temporal methods (GRU-D/mTAN/Neural CDE/Transformer) only if data support.
- AI stays retrospective then shadow-only. No clinician-facing risk claim before independent validation and regulatory assessment.

## Commercial model hypothesis
Start B2B clinic/hospital subscription or pilot licensing. Test pricing with real buyers; do not use consumer managed-care bundle prices as B2B SaaS comparables. Bottom-up sizing:
`Verified reachable sites × observed annual contract value × realistically attainable penetration`.
Every factor must be grounded in a clinic list, customer interview/pilot or defensible source. Do not invent TAM/SAM/SOM.

## Go-to-market sequence
1. Interview clinicians, clinic administrators and coordinators; observe pre-visit/follow-up workflow.
2. Secure 2–3 design-partner clinics and lawful data access.
3. Pilot record consolidation and timeline with authorised, minimised data.
4. Measure clinician time, completion, correction burden, repeat usage and willingness to pay.
5. Perform data-feasibility and retrospective model research.
6. Run AI in silent/shadow mode with pre-specified outcomes.
7. Consider controlled CDS release only after clinical, safety, regulatory and prospective workflow gates.

## GO / revise / stop
**GO** when recurring workflow pain is verified, at least one lawful data partner provides adequate longitudinal variables, measurable workflow value is shown, and the organisation accepts privacy/regulatory obligations.

**REVISE** if data are incomplete but a narrower product/workflow remains valuable.

**STOP or pivot** if clinicians do not value the workflow, no lawful data path exists, medication events cannot be linked to outcomes, the product adds workload, or prediction does not offer clinically meaningful value beyond simpler baselines.

## Explicitly not proven
- No product-market fit or verified willingness to pay.
- No unique competitive gap established.
- No verified novelty/superiority of candidate model.
- No patient-level clinical benefit, regulatory clearance or clinical deployment.
- No completed independent clinical validation.
