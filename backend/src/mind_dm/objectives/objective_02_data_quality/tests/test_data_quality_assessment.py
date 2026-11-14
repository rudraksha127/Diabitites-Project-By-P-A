"""Unit tests for Objective 02 data quality assessments.

The underlying detectors are covered by ``backend/tests/missingness/`` and
``backend/tests/signal_quality/``; these tests cover the objective-level assembly,
including the adequacy decision and the clinician-facing notes.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from mind_dm.objectives.objective_02_data_quality.services.quality import (
    DataQualityService,
)

BASE_TIME = datetime(2026, 3, 1, 0, 0, tzinfo=timezone.utc)


def _grid(count: int, interval_minutes: int = 15) -> list[datetime]:
    return [BASE_TIME + timedelta(minutes=interval_minutes * i) for i in range(count)]


def test_regular_complete_series_is_sufficient_without_gaps() -> None:
    timestamps = _grid(20)
    values = [110.0 + i for i in range(20)]

    assessment = DataQualityService.assess_series(
        timestamps, values, patient_id="patient-synthetic-002"
    )

    assert assessment.n_observations == 20
    assert assessment.n_valid == 20
    assert assessment.missing_rate == 0.0
    assert assessment.gap_count == 0
    assert assessment.longest_gap_minutes == 0.0
    assert assessment.is_sufficient_for_analysis is True
    assert assessment.quality_notes == []
    assert assessment.is_diagnostic is False


def test_absent_and_zero_readings_are_counted_as_missing() -> None:
    values = [120.0] * 20
    values[3] = None
    values[7] = 0.0

    assessment = DataQualityService.assess_series(_grid(20), values)

    assert assessment.n_valid == 18
    assert assessment.missing_rate == pytest.approx(0.1)


def test_zero_readings_can_be_retained_when_explicitly_allowed() -> None:
    values = [120.0] * 20
    values[3] = 0.0

    assessment = DataQualityService.assess_series(_grid(20), values, allow_zero=True)

    assert assessment.n_valid == 20
    assert assessment.missing_rate == 0.0


def test_major_sensor_outage_is_detected_and_described() -> None:
    # First block covers 00:00-01:00, the second resumes 24 hours after the last reading.
    resume_at = BASE_TIME + timedelta(days=1, minutes=60)
    timestamps = _grid(5) + [resume_at + timedelta(minutes=15 * i) for i in range(15)]
    values = [118.0] * 20

    assessment = DataQualityService.assess_series(timestamps, values)

    assert assessment.gap_count == 1
    assert assessment.longest_gap_minutes >= 1440.0
    assert assessment.total_gap_minutes >= 1440.0
    assert assessment.wear_completeness_ratio < 1.0
    assert any("sensor outage" in note for note in assessment.quality_notes)


def test_sparse_series_is_flagged_insufficient() -> None:
    assessment = DataQualityService.assess_series(_grid(4), [105.0, 106.0, 107.0, 108.0])

    assert assessment.is_sufficient_for_analysis is False
    assert any("minimum" in note for note in assessment.quality_notes)


def test_high_missing_rate_is_reported() -> None:
    values = [None] * 8 + [115.0] * 12

    assessment = DataQualityService.assess_series(_grid(20), values)

    assert assessment.missing_rate == pytest.approx(0.4)
    assert any("Missing values affect" in note for note in assessment.quality_notes)


def test_positional_mismatch_is_rejected() -> None:
    with pytest.raises(ValueError, match="positionally aligned"):
        DataQualityService.assess_series(_grid(5), [100.0, 101.0])


def test_empty_series_is_rejected() -> None:
    with pytest.raises(ValueError, match="At least one timestamp"):
        DataQualityService.assess_series([], [])
