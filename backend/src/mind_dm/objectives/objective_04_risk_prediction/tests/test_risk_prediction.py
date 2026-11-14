"""Unit tests for Objective 04 risk scoring and abstention.

Tier boundary behaviour and the sufficiency gates themselves are covered by
``backend/tests/calibration/`` and ``backend/tests/uncertainty/``; these tests
verify the objective-level composition and its refusal behaviour.
"""

from __future__ import annotations

import pytest

from mind_dm.evaluation.abstention import PredictionDeliveryStatus
from mind_dm.evaluation.calibration import (
    ClinicalWarningEngine,
    ClinicalWarningThresholds,
    WarningTier,
)
from mind_dm.objectives.objective_04_risk_prediction.services.prediction import (
    RiskPredictionService,
    default_clinical_thresholds,
)

PATIENT = "patient-synthetic-004"
SUFFICIENT_CONTEXT = {
    "visit_count": 4,
    "observation_span_days": 180.0,
    "recency_days": 30.0,
}


def test_high_probability_maps_to_red_with_clinician_review() -> None:
    result = RiskPredictionService().score_patient(
        patient_id=PATIENT, calibrated_risk_probability=0.91, **SUFFICIENT_CONTEXT
    )

    assert result.delivery_status is PredictionDeliveryStatus.EVALUATED
    assert result.warning_tier is WarningTier.RED
    assert result.recommended_followup_days == 35
    assert result.alert_action is not None
    assert result.is_diagnostic is False
    assert result.statutory_watermark == ClinicalWarningEngine.STATUTORY_WATERMARK
    assert "Non-Device" in result.statutory_watermark


def test_mid_probability_maps_to_amber() -> None:
    result = RiskPredictionService().score_patient(
        patient_id=PATIENT, calibrated_risk_probability=0.42, **SUFFICIENT_CONTEXT
    )

    assert result.warning_tier is WarningTier.AMBER
    assert result.recommended_followup_days == 60


def test_low_probability_maps_to_green_with_routine_followup() -> None:
    result = RiskPredictionService().score_patient(
        patient_id=PATIENT, calibrated_risk_probability=0.02, **SUFFICIENT_CONTEXT
    )

    assert result.warning_tier is WarningTier.GREEN
    assert result.recommended_followup_days == 90


def test_single_visit_abstains_instead_of_scoring() -> None:
    result = RiskPredictionService().score_patient(
        patient_id=PATIENT,
        calibrated_risk_probability=0.99,
        visit_count=1,
        observation_span_days=180.0,
        recency_days=10.0,
    )

    assert result.delivery_status is PredictionDeliveryStatus.ABSTAINED_SPARSE_DATA
    assert result.warning_tier is None
    assert result.recommended_followup_days is None
    assert result.data_sufficiency.is_sufficient is False
    assert "insufficient_encounters" in result.data_sufficiency.rejection_reasons
    assert "Abstained" in (result.alert_action or "")


def test_stale_record_abstains_with_stale_status() -> None:
    result = RiskPredictionService().score_patient(
        patient_id=PATIENT,
        calibrated_risk_probability=0.60,
        visit_count=3,
        observation_span_days=200.0,
        recency_days=600.0,
    )

    assert result.delivery_status is PredictionDeliveryStatus.ABSTAINED_STALE_DATA
    assert result.warning_tier is None
    assert "stale_data" in result.data_sufficiency.rejection_reasons


def test_missing_baseline_lab_abstains() -> None:
    result = RiskPredictionService().score_patient(
        patient_id=PATIENT,
        calibrated_risk_probability=0.30,
        has_baseline_hba1c=False,
        **SUFFICIENT_CONTEXT,
    )

    assert result.warning_tier is None
    assert "missing_critical_labs" in result.data_sufficiency.rejection_reasons


def test_probability_outside_unit_interval_is_rejected() -> None:
    with pytest.raises(ValueError, match="within \\[0, 1\\]"):
        RiskPredictionService().score_patient(
            patient_id=PATIENT, calibrated_risk_probability=1.4, **SUFFICIENT_CONTEXT
        )


def test_custom_thresholds_are_honoured() -> None:
    thresholds = ClinicalWarningThresholds(
        amber_threshold=0.30,
        red_threshold=0.50,
        green_rationale="custom green",
        amber_rationale="custom amber",
        red_rationale="custom red",
    )

    result = RiskPredictionService(thresholds).score_patient(
        patient_id=PATIENT, calibrated_risk_probability=0.55, **SUFFICIENT_CONTEXT
    )

    assert result.warning_tier is WarningTier.RED
    assert result.clinical_rationale == "custom red"


def test_inverted_thresholds_are_rejected() -> None:
    with pytest.raises(ValueError, match="must be strictly less than"):
        ClinicalWarningThresholds(
            amber_threshold=0.80,
            red_threshold=0.50,
            green_rationale="g",
            amber_rationale="a",
            red_rationale="r",
        )


def test_default_thresholds_are_the_documented_operating_points() -> None:
    thresholds = default_clinical_thresholds()

    assert thresholds.amber_threshold == pytest.approx(0.10)
    assert thresholds.red_threshold == pytest.approx(0.75)
