# Objective 05: Digital Decision Support

## What this objective does

It assembles the clinician-facing **decision support card**: the warning tier, the
evidence behind it, the data-sufficiency caveat, suggested review actions, and the
statement that the clinician remains in charge.

## What problem it solves

A bare probability is not decision support. Clinicians need to see *why* a patient
is flagged and *what to do next*, while the interface must never imply the system
is diagnosing or prescribing. This objective defines that presentation contract in
one place, so every consumer shows the same disclaimers and the same
clinician-authority statement.

## What input it receives

- `patient_id`
- `warning_tier` (Green / Amber / Red) — already computed upstream
- `calibrated_risk_probability`
- `contributing_evidence` — observational evidence lines
- `data_sufficiency_note`

The tier and probability are **inputs**, not computed here. This objective
therefore does not import Objective 04 or any other objective; any scoring source
can produce the card.

## What processing happens

1. Validate the probability range and the tier.
2. Validate every evidence line against the shared non-causal language gate — a
   forbidden term such as "caused" raises an error instead of reaching the screen.
3. Select the tier headline and the suggested clinician review actions.
4. Attach the statutory non-device watermark and the clinician-authority statement.

## What output it generates

`DecisionSupportCard` (`schemas/card.py`) with:

- `warning_tier`, `calibrated_risk_probability`, `headline`,
- `contributing_evidence` (truncated to 5 lines by default),
- `data_sufficiency_note`, `clinician_actions`,
- `clinician_authority_statement`, `statutory_disclaimer`,
- `is_diagnostic: false`.

## Which shared modules it uses

| Shared module | Why |
|---|---|
| `mind_dm.evaluation.calibration.WarningTier` | Single tier vocabulary shared with scoring |
| `mind_dm.evaluation.calibration.ClinicalWarningEngine` | Reuses `STATUTORY_WATERMARK` |
| `mind_dm.evaluation.explainability.assert_non_causal_language` | Blocks causal claims in evidence |

The review queue, audit ledger, authentication and API routing already live in
`mind_dm/clinical/`, `mind_dm/api/` and `mind_dm/security/`; this objective does not
duplicate them.

## Where its tests are located

- Unit tests (this objective):
  `backend/src/mind_dm/objectives/objective_05_digital_decision_support/tests/test_decision_support_card.py`
- Supporting engines: `backend/tests/clinical/`, `backend/tests/explainability/`,
  `backend/tests/api/`
- Contract tests: `backend/tests/contracts/`

```bash
cd backend
pytest src/mind_dm/objectives/objective_05_digital_decision_support/tests -q
```
