"""Unit tests for Signal Quality Taxonomy."""

import pytest
from mind_dm.data_engineering.signal_quality.taxonomy import (
    ArtefactCategory,
    SignalQualityStatus,
    ValidationStatus,
    TAXONOMY_METADATA,
)


def test_artefact_categories_coverage():
    expected_categories = [
        "CATEGORY_A_POTENTIAL_RANDOM_NOISE",
        "CATEGORY_B_ISOLATED_SPIKE",
        "CATEGORY_C_ISOLATED_DROP",
        "CATEGORY_D_PRESSURE_INDUCED_ATTENUATION",
        "CATEGORY_E_PLATEAU_STUCK_SIGNAL",
        "CATEGORY_F_SENSOR_DRIFT",
        "CATEGORY_G_DISCONTINUITY",
        "CATEGORY_H_SENSOR_SESSION_TRANSITION",
        "CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE",
        "CATEGORY_J_PHYSIOLOGICAL_SENSOR_LAG",
        "CATEGORY_K_UNKNOWN_ANOMALY",
    ]
    actual_categories = [c.value for c in ArtefactCategory]
    assert len(actual_categories) == 11
    for exp in expected_categories:
        assert exp in actual_categories


def test_signal_quality_statuses():
    expected_statuses = [
        "HIGH_CONFIDENCE_OBSERVATION",
        "ACCEPTABLE_SIGNAL",
        "REVIEW_RECOMMENDED",
        "SUSPECTED_ARTEFACT",
        "UNCONFIRMED_SENSOR_ISSUE",
        "INSUFFICIENT_EVIDENCE",
    ]
    actual_statuses = [s.value for s in SignalQualityStatus]
    for exp in expected_statuses:
        assert exp in actual_statuses


def test_pisa_default_validation_is_suspected():
    # Mandatory rule: PISA without physical sensor must be SUSPECTED_PISA
    pisa_meta = TAXONOMY_METADATA[ArtefactCategory.CATEGORY_D_PRESSURE_INDUCED_ATTENUATION]
    assert pisa_meta["default_validation"] == ValidationStatus.SUSPECTED_PISA
