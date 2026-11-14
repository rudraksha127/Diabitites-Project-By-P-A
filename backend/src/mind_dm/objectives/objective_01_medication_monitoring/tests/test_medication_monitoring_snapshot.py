"""Unit tests for Objective 01 medication monitoring snapshots.

These tests exercise the objective orchestration layer only; medication semantics
are covered by ``backend/tests/medications/``.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from mind_dm.medications.models import (
    DecoupledTimestamps,
    MedicationEventResponse,
    MedicationEventType,
    MedicationEvidenceTier,
    PatientMedicationLedgerResponse,
)
from mind_dm.objectives.objective_01_medication_monitoring.services.monitoring import (
    MedicationMonitoringService,
)

BASE_TIME = datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc)


def _timestamps(effective_time: datetime) -> DecoupledTimestamps:
    return DecoupledTimestamps(
        effective_time=effective_time,
        recorded_time=effective_time,
        received_time=effective_time,
        available_time=effective_time,
    )


def _event(
    medication_name: str = "Metformin",
    event_type: MedicationEventType = MedicationEventType.PRESCRIPTION_ORDER,
    tier: MedicationEvidenceTier = MedicationEvidenceTier.TIER_1_PRESCRIPTION,
    effective_time: datetime = BASE_TIME,
    is_active: bool = True,
) -> MedicationEventResponse:
    return MedicationEventResponse(
        event_id=f"evt-{medication_name}-{effective_time.isoformat()}",
        patient_id="patient-synthetic-001",
        tenant_id="tenant-synthetic",
        medication_name=medication_name,
        event_type=event_type,
        evidence_tier=tier,
        timestamps=_timestamps(effective_time),
        source_system="CLINIC_EHR",
        is_active=is_active,
        confidence_score=1.0,
        provenance_hash="0" * 64,
        idempotency_key="1" * 64,
        created_at=effective_time,
    )


def _ledger(events: list[MedicationEventResponse]) -> PatientMedicationLedgerResponse:
    return PatientMedicationLedgerResponse(
        patient_id="patient-synthetic-001",
        tenant_id="tenant-synthetic",
        total_events=len(events),
        active_regimens_count=sum(1 for event in events if event.is_active),
        events=events,
    )


def test_snapshot_summarises_tiers_span_and_medications() -> None:
    events = [
        _event(effective_time=BASE_TIME),
        _event(
            medication_name="Empagliflozin",
            event_type=MedicationEventType.DISPENSING,
            tier=MedicationEvidenceTier.TIER_2_DISPENSING,
            effective_time=BASE_TIME + timedelta(days=45),
        ),
    ]

    snapshot = MedicationMonitoringService.build_snapshot(_ledger(events))

    assert snapshot.total_events == 2
    assert snapshot.observation_span_days == pytest.approx(45.0)
    assert snapshot.observation_start == BASE_TIME
    assert snapshot.observed_medications == ["Empagliflozin", "Metformin"]
    assert snapshot.has_direct_prescription_evidence is True
    assert snapshot.has_verified_ingestion_evidence is False
    assert snapshot.is_diagnostic is False

    coverage = {item.tier: item for item in snapshot.evidence_tier_coverage}
    assert coverage[MedicationEvidenceTier.TIER_1_PRESCRIPTION].event_count == 1
    assert coverage[MedicationEvidenceTier.TIER_2_DISPENSING].proportion == pytest.approx(0.5)
    assert sum(item.proportion for item in snapshot.evidence_tier_coverage) == pytest.approx(1.0)


def test_empty_ledger_reports_no_events_and_zero_span() -> None:
    snapshot = MedicationMonitoringService.build_snapshot(_ledger([]))

    assert snapshot.total_events == 0
    assert snapshot.observation_span_days == 0.0
    assert snapshot.observation_start is None
    assert snapshot.evidence_tier_coverage == []
    assert snapshot.has_direct_prescription_evidence is False
    assert any("No medication events are recorded" in note for note in snapshot.monitoring_notes)


def test_self_report_only_ledger_is_flagged_as_unverified() -> None:
    events = [
        _event(
            event_type=MedicationEventType.SELF_REPORT,
            tier=MedicationEvidenceTier.TIER_4_SELF_REPORT,
            effective_time=BASE_TIME + timedelta(days=offset),
        )
        for offset in (0, 10, 20)
    ]

    snapshot = MedicationMonitoringService.build_snapshot(_ledger(events))

    assert snapshot.has_direct_prescription_evidence is False
    assert any("self-report (Tier 4) only" in note for note in snapshot.monitoring_notes)
    assert any("No prescription-tier" in note for note in snapshot.monitoring_notes)
    assert any("below the 30-day minimum" in note for note in snapshot.monitoring_notes)


def test_long_span_without_trend_caveat_when_observations_are_spaced() -> None:
    events = [
        _event(effective_time=BASE_TIME),
        _event(effective_time=BASE_TIME + timedelta(days=120)),
    ]

    snapshot = MedicationMonitoringService.build_snapshot(_ledger(events))

    assert snapshot.observation_span_days == pytest.approx(120.0)
    assert not any("30-day minimum" in note for note in snapshot.monitoring_notes)
