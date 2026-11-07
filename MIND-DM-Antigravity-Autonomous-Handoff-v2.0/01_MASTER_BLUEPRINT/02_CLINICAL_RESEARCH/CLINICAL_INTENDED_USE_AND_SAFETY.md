# Clinical Intended Use, Safety and Human Oversight

**Status:** Research-stage intended-use draft. Not a regulatory determination or clinical deployment authorization.

## Proposed intended-use statement (draft)

MIND-DM is a research-stage software platform intended to organize and analyze authorized longitudinal records for adults with Type 2 diabetes and to investigate whether evidence-linked, uncertainty-aware risk indicators can support a qualified healthcare professional's review of possible deterioration in glycaemic control. The platform does not diagnose, prescribe, recommend medication changes, determine medication effectiveness, or replace professional judgment.

The wording must be reviewed by clinical, legal and regulatory specialists before external use. Intended-purpose wording does not by itself determine regulatory classification.

## Not intended for

- Autonomous diagnosis or triage.
- Autonomous prescription, dose selection, dose adjustment, stopping or starting medication.
- Patient-directed medication advice or autonomous counselling.
- Emergency monitoring or life-critical alarms in the initial release.
- Inferring actual medication ingestion from an order, dispense or refill record.
- Replacing an EMR, clinician or clinical assessment.
- Presenting an unvalidated model score as a clinical probability or established diagnosis.

## Human oversight

- Outputs are review signals, not instructions.
- A clinician can acknowledge, dismiss, override or defer a signal with a reason.
- The system records the model version, timestamp, input-data cutoff, explanation, uncertainty and reviewer action.
- Patient-facing views use approved neutral language and must not imply diagnosis or medication failure.
- If the data are stale, sparse, conflicting, out-of-distribution or below a prespecified sufficiency threshold, the model abstains or returns an explicit insufficient-evidence state.
- No alert may bypass the institution's approved clinical escalation policy.

## Hazard analysis starter set

| Hazard | Potential harm | Initial control |
|---|---|---|
| False negative | Deterioration not surfaced | Sensitivity/false-negative analysis; no reliance on MIND-DM as sole monitor |
| False positive | Anxiety, unnecessary work or intervention | Calibrated thresholds, prioritization, clinician review |
| Stale data | Misleading risk estimate | Data freshness display and abstention |
| Incorrect units/timestamps | Wrong trend | Unit registry, validation and provenance |
| Medication-event conflation | Incorrect treatment interpretation | Distinct event types and evidence levels |
| Dataset shift | Degraded prediction | Monitoring, validation, rollback and abstention |
| Automation bias | Over-trust in model | Evidence-first UI, explicit limitations and training |
| Access breach | Patient privacy harm | Least privilege, tenant isolation, audit and incident response |
| Silent model update | Unreviewed changed behaviour | Version pinning, staged release and rollback |

Maintain a formal hazard log using a risk-management process appropriate to intended use. Severity/probability scoring and residual-risk acceptance require qualified review.

## Regulatory assessment

India is the initial target jurisdiction only as a working assumption. CDSCO published a Medical Device Software guidance document under MDR-2017 in July 2026. The actual intended purpose, outputs, user, claims and functionality must be reviewed by an experienced regulatory specialist to determine applicability, classification and pathway. Do not claim the software is exempt or compliant merely because it is described as research or wellness software.

Assess relevant frameworks and standards where applicable, including CDSCO MDR 2017/MDSW guidance, quality-management and software-lifecycle expectations, risk management, cybersecurity, clinical evaluation and post-market obligations. IEC 62304 and ISO 14971 are reference standards to assess, not claims of compliance.

## Ethics and data governance

Before processing identifiable or sensitive health information, determine the institutional ethics-review requirements, consent or waiver basis, data-use agreements, de-identification method, retention, access and deletion controls. Apply privacy-by-design and data minimization. Treat DPDP commencement as phased and verify current legal obligations with counsel.

## Release boundary

Retrospective model development, shadow-mode evaluation and a controlled research workflow are separate release states. A positive retrospective metric does not authorize clinical use. External validation, prospective workflow assessment, clinical safety review and regulatory review are separate gates.
