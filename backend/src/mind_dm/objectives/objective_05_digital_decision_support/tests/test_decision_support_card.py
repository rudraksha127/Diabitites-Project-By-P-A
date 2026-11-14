"""Unit tests for Objective 05 decision support cards."""

from __future__ import annotations

import pytest

from mind_dm.evaluation.calibration import ClinicalWarningEngine, WarningTier
from mind_dm.evaluation.explainability import CausalLanguageViolationError
from mind_dm.objectives.objective_05_digital_decision_support.services.decision_support import (
    DecisionSupportService,
)

PATIENT = "patient-synthetic-005"


def test_red_card_carries_review_actions_and_authority_statement() -> None:
    card = DecisionSupportService.build_card(
        patient_id=PATIENT,
        warning_tier=WarningTier.RED,
        calibrated_risk_probability=0.88,
    )

    assert card.warning_tier is WarningTier.RED
    assert "in-consult clinician review" in card.headline
    assert len(card.clinician_actions) == 2
    assert any("consultation" in action for action in card.clinician_actions)
    assert card.clinician_authority_statement.startswith("The treating Registered Medical")
    assert card.statutory_disclaimer == ClinicalWarningEngine.STATUTORY_WATERMARK
    assert card.is_diagnostic is False


def test_green_card_suggests_routine_followup() -> None:
    card = DecisionSupportService.build_card(
        patient_id=PATIENT,
        warning_tier=WarningTier.GREEN,
        calibrated_risk_probability=0.03,
    )

    assert "routine follow-up" in card.headline
    assert any("standard follow-up" in action for action in card.clinician_actions)


def test_evidence_lines_are_preserved_and_truncated() -> None:
    evidence = [f"Observed glucose variability on day {i} is elevated." for i in range(8)]

    card = DecisionSupportService.build_card(
        patient_id=PATIENT,
        warning_tier=WarningTier.AMBER,
        calibrated_risk_probability=0.4,
        contributing_evidence=evidence,
    )

    assert len(card.contributing_evidence) == 5
    assert card.contributing_evidence[0] == evidence[0]


def test_causal_evidence_is_rejected() -> None:
    with pytest.raises(CausalLanguageViolationError):
        DecisionSupportService.build_card(
            patient_id=PATIENT,
            warning_tier=WarningTier.RED,
            calibrated_risk_probability=0.8,
            contributing_evidence=["Missed doses caused the glucose rise."],
        )


def test_probability_outside_unit_interval_is_rejected() -> None:
    with pytest.raises(ValueError, match="within \\[0, 1\\]"):
        DecisionSupportService.build_card(
            patient_id=PATIENT,
            warning_tier=WarningTier.AMBER,
            calibrated_risk_probability=-0.2,
        )


def test_unknown_tier_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported warning tier"):
        DecisionSupportService.build_card(
            patient_id=PATIENT,
            warning_tier="urgent",  # type: ignore[arg-type]
            calibrated_risk_probability=0.5,
        )


def test_sufficiency_note_is_carried_through() -> None:
    note = "Record is stale: most recent lab is over 18 months old."

    card = DecisionSupportService.build_card(
        patient_id=PATIENT,
        warning_tier=WarningTier.AMBER,
        calibrated_risk_probability=0.25,
        data_sufficiency_note=note,
    )

    assert card.data_sufficiency_note == note
