"""Unit tests for Objective 03 observed before/after medication response."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from mind_dm.evaluation.explainability import (
    CausalLanguageViolationError,
    assert_non_causal_language,
)
from mind_dm.objectives.objective_03_medication_response.services.response import (
    MedicationResponseService,
)

CHANGE_TIME = datetime(2026, 5, 1, 8, 0, tzinfo=timezone.utc)


def _series(start_offset_days: float, count: int, value: float) -> list[tuple[datetime, float]]:
    return [
        (CHANGE_TIME + timedelta(days=start_offset_days, hours=12 * i), value)
        for i in range(count)
    ]


def test_lowering_glucose_trend_is_reported_as_an_association() -> None:
    observations = _series(-10, 6, 180.0) + _series(5, 6, 150.0)

    comparison = MedicationResponseService.compare_windows(
        observations,
        change_time=CHANGE_TIME,
        medication_name="Metformin",
        patient_id="patient-synthetic-003",
        metric_name="glucose",
    )

    assert comparison.before.n_observations == 6
    assert comparison.after.n_observations == 6
    assert comparison.before.mean_value == pytest.approx(180.0)
    assert comparison.after.mean_value == pytest.approx(150.0)
    assert comparison.absolute_change == pytest.approx(-30.0)
    assert comparison.relative_change_pct == pytest.approx(-16.67)
    assert comparison.is_interpretable is True
    assert "observed association" in comparison.interpretation
    assert "responsible" in comparison.interpretation
    assert comparison.is_diagnostic is False

    # The shared statutory gate must accept the generated wording.
    assert_non_causal_language(comparison.interpretation)


def test_insufficient_after_window_withholds_the_point_estimate() -> None:
    observations = _series(-10, 6, 180.0) + _series(5, 2, 150.0)

    comparison = MedicationResponseService.compare_windows(
        observations, change_time=CHANGE_TIME, medication_name="Empagliflozin"
    )

    assert comparison.after.n_observations == 2
    assert comparison.is_interpretable is False
    assert comparison.interpretation.startswith("Not interpretable")
    assert any("withheld" in caveat for caveat in comparison.caveats)


def test_empty_after_window_produces_no_absolute_change() -> None:
    observations = _series(-10, 6, 180.0)

    comparison = MedicationResponseService.compare_windows(
        observations, change_time=CHANGE_TIME, medication_name="Metformin"
    )

    assert comparison.after.mean_value is None
    assert comparison.after.n_observations == 0
    assert comparison.absolute_change is None
    assert comparison.relative_change_pct is None
    assert comparison.is_interpretable is False


def test_readings_outside_the_window_are_excluded() -> None:
    observations = (
        _series(-60, 4, 300.0)  # far before the window
        + _series(-10, 6, 180.0)
        + _series(5, 6, 150.0)
        + _series(60, 4, 90.0)  # far after the window
    )

    comparison = MedicationResponseService.compare_windows(
        observations, change_time=CHANGE_TIME, medication_name="Metformin", window_days=30
    )

    assert comparison.before.n_observations == 6
    assert comparison.after.n_observations == 6
    assert comparison.before.mean_value == pytest.approx(180.0)
    assert comparison.after.mean_value == pytest.approx(150.0)


def test_window_width_controls_which_readings_count() -> None:
    observations = _series(-20, 6, 180.0) + _series(20, 6, 150.0)

    narrow = MedicationResponseService.compare_windows(
        observations, change_time=CHANGE_TIME, medication_name="Metformin", window_days=10
    )
    wide = MedicationResponseService.compare_windows(
        observations, change_time=CHANGE_TIME, medication_name="Metformin", window_days=30
    )

    assert narrow.before.n_observations == 0
    assert wide.before.n_observations == 6
    assert wide.is_interpretable is True


def test_invalid_window_width_is_rejected() -> None:
    with pytest.raises(ValueError, match="window_days must be positive"):
        MedicationResponseService.compare_windows(
            [], change_time=CHANGE_TIME, medication_name="Metformin", window_days=0
        )


def test_causal_wording_is_still_blocked_by_the_shared_gate() -> None:
    with pytest.raises(CausalLanguageViolationError):
        assert_non_causal_language("Metformin caused the glucose drop.")
