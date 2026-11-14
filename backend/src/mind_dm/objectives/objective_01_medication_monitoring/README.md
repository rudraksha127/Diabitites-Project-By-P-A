# Objective 01: Medication Monitoring

## What this objective does

It answers one question for a clinician: **what medication evidence do we actually
have for this patient, and how strong is it?**

The module takes a patient's canonical medication ledger and produces a compact
snapshot: how many events exist, at which evidence tiers, over what time span, for
which medications, and which caveats apply.

## What problem it solves

Medication data arrives in fragments: an EHR prescription here, a pharmacy
dispensing there, a patient's recollection somewhere else. Treating all of it as
"the patient took this drug" is unsafe. This objective keeps the evidence types
separate so that:

- a prescription is never silently reported as confirmed intake (BR-MED-001),
- self-reported history is visibly marked as unverified,
- downstream response analysis knows whether the medication context is trustworthy.

## What input it receives

A `PatientMedicationLedgerResponse` from the shared medication module. Each event
carries a 5-tier evidence classification:

| Tier | Meaning |
|---|---|
| 1 | Prescription / clinical order |
| 2 | Pharmacy dispensing |
| 3 | Administration (bedside, confirmed) |
| 4 | Patient self-report |
| 5 | Verified ingestion (sensor / smart cap) |

## What processing happens

1. Read every event in the ledger.
2. Count events per evidence tier and compute each tier's share.
3. Find the earliest and latest **effective** event time and the span between them.
4. List the distinct medications observed.
5. Add plain-language caveats when prescription evidence is missing, when only
   self-report exists, or when the observation span is shorter than 30 days.

No ingestion is inferred, and no dose recommendation is produced.

## What output it generates

`MedicationMonitoringSnapshot` (`schemas/monitoring.py`) with:

- `evidence_tier_coverage` — count and proportion per tier,
- `observation_start` / `observation_end` / `observation_span_days`,
- `observed_medications`, `has_direct_prescription_evidence`,
  `has_verified_ingestion_evidence`,
- `monitoring_notes` — the caveats a clinician should read,
- `is_diagnostic: false` plus the statutory non-device disclaimer.

## Which shared modules it uses

| Shared module | Why |
|---|---|
| `mind_dm.medications.models` | Canonical event model and the single 5-tier evidence hierarchy |
| `mind_dm.medications.service` | Produces the ledger this objective summarises |

Medication ingestion, CSV/XLSX imports, idempotency and quarantine are **not**
reimplemented here; they stay in `mind_dm/medications/`. This objective only
orchestrates them.

## Where its tests are located

- Unit tests (this objective):
  `backend/src/mind_dm/objectives/objective_01_medication_monitoring/tests/test_medication_monitoring_snapshot.py`
- Underlying ledger behaviour: `backend/tests/medications/`
- Contract tests: `backend/tests/contracts/`

Run this objective's tests only:

```bash
cd backend
pytest src/mind_dm/objectives/objective_01_medication_monitoring/tests -q
```
