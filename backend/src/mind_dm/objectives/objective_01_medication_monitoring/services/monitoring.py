"""Objective 01 (Medication Monitoring) service.

Purpose
-------
Turn a canonical :class:`PatientMedicationLedgerResponse` into a compact,
evidence-aware monitoring snapshot that a clinician can read quickly, and that
objectives 03 and 04 can consume as context.

Design notes
------------
* All medication modelling is delegated to ``mind_dm.medications``. This module
  contains no medication semantics of its own, so there is exactly one place that
  defines the 5-tier evidence hierarchy.
* The snapshot is descriptive. It never converts a prescription into an ingestion
  claim (BR-MED-001) and never produces a dose recommendation.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from typing import List, Optional

from mind_dm.medications.models import (
    MedicationEvidenceTier,
    PatientMedicationLedgerResponse,
)
from mind_dm.objectives.objective_01_medication_monitoring.schemas.monitoring import (
    EvidenceTierCoverage,
    MedicationMonitoringSnapshot,
)

#: Minimum observation span before longitudinal trends are worth interpreting.
MIN_INTERPRETABLE_SPAN_DAYS: float = 30.0


class MedicationMonitoringService:
    """Builds evidence-coverage snapshots from the canonical medication ledger."""

    @staticmethod
    def build_snapshot(
        ledger: PatientMedicationLedgerResponse,
        min_interpretable_span_days: float = MIN_INTERPRETABLE_SPAN_DAYS,
    ) -> MedicationMonitoringSnapshot:
        """Summarise a patient's medication ledger.

        Args:
            ledger: Canonical ledger response returned by the medication service.
            min_interpretable_span_days: Observation span below which the snapshot
                reports that longitudinal interpretation is limited.

        Returns:
            A :class:`MedicationMonitoringSnapshot` describing evidence coverage,
            observation span and plain-language monitoring caveats.
        """
        events = list(ledger.events)
        total_events = len(events)

        tier_counts: Counter[MedicationEvidenceTier] = Counter(
            event.evidence_tier for event in events
        )

        coverage: List[EvidenceTierCoverage] = [
            EvidenceTierCoverage(
                tier=tier,
                event_count=count,
                proportion=round(count / total_events, 4) if total_events else 0.0,
            )
            for tier, count in sorted(tier_counts.items(), key=lambda item: item[0].value)
        ]

        effective_times = sorted(event.timestamps.effective_time for event in events)
        observation_start: Optional[datetime] = effective_times[0] if effective_times else None
        observation_end: Optional[datetime] = effective_times[-1] if effective_times else None
        span_days = 0.0
        if observation_start is not None and observation_end is not None:
            span_days = round(
                (observation_end - observation_start).total_seconds() / 86_400.0, 2
            )

        medications = sorted({event.medication_name for event in events})
        has_prescription = MedicationEvidenceTier.TIER_1_PRESCRIPTION in tier_counts
        has_verified_ingestion = (
            MedicationEvidenceTier.TIER_5_VERIFIED_INGESTION in tier_counts
        )

        notes = MedicationMonitoringService._monitoring_notes(
            total_events=total_events,
            tier_counts=tier_counts,
            span_days=span_days,
            min_interpretable_span_days=min_interpretable_span_days,
        )

        return MedicationMonitoringSnapshot(
            patient_id=ledger.patient_id,
            tenant_id=ledger.tenant_id,
            total_events=total_events,
            active_regimens_count=ledger.active_regimens_count,
            observation_start=observation_start,
            observation_end=observation_end,
            observation_span_days=span_days,
            evidence_tier_coverage=coverage,
            observed_medications=medications,
            has_direct_prescription_evidence=has_prescription,
            has_verified_ingestion_evidence=has_verified_ingestion,
            monitoring_notes=notes,
            statutory_disclaimer=ledger.statutory_disclaimer,
        )

    @staticmethod
    def _monitoring_notes(
        total_events: int,
        tier_counts: Counter[MedicationEvidenceTier],
        span_days: float,
        min_interpretable_span_days: float,
    ) -> List[str]:
        """Explain, in clinician-readable language, what the evidence can support."""
        notes: List[str] = []

        if total_events == 0:
            notes.append(
                "No medication events are recorded for this patient. Monitoring and "
                "response analysis cannot start until the ledger is populated."
            )
            return notes

        if MedicationEvidenceTier.TIER_1_PRESCRIPTION not in tier_counts:
            notes.append(
                "No prescription-tier (Tier 1) evidence is recorded. Regimen changes "
                "reported at lower evidence tiers should be confirmed against the "
                "prescription record."
            )

        has_administration = MedicationEvidenceTier.TIER_3_ADMINISTRATION in tier_counts
        if (
            MedicationEvidenceTier.TIER_4_SELF_REPORT in tier_counts
            and not has_administration
            and MedicationEvidenceTier.TIER_5_VERIFIED_INGESTION not in tier_counts
        ):
            notes.append(
                "Medication history relies on self-report (Tier 4) only. Intake is not "
                "verified; treat adherence-related conclusions as provisional."
            )

        if span_days < min_interpretable_span_days:
            notes.append(
                f"Observation span is {span_days:.1f} days, below the "
                f"{min_interpretable_span_days:.0f}-day minimum for longitudinal "
                "trend interpretation."
            )

        return notes


#: Shared instance mirroring the module-level singleton convention in the backend.
medication_monitoring_service = MedicationMonitoringService()


__all__ = ["MIN_INTERPRETABLE_SPAN_DAYS", "MedicationMonitoringService", "medication_monitoring_service"]
