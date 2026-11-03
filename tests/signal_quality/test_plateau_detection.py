"""Unit tests for PlateauDetector."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.signal_quality.plateau_detection import PlateauDetector
from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory


def test_plateau_sensor_saturation_ceiling():
    # Stuck at 400.0 mg/dL for 6 consecutive 15-min points (75 min)
    times = pd.date_range("2026-01-01 10:00", periods=6, freq="15min")
    vals = np.full(6, 400.0)

    detector = PlateauDetector(min_consecutive_identical=5, min_duration_minutes=60.0)
    records = detector.screen_events(vals, times)

    assert len(records) == 1
    assert records[0].artefact_category == ArtefactCategory.CATEGORY_E_PLATEAU_STUCK_SIGNAL
    assert records[0].confidence_score >= 0.80
    assert records[0].is_true_extreme_protected is True


def test_plateau_normal_variable_signal():
    times = pd.date_range("2026-01-01 10:00", periods=8, freq="15min")
    vals = np.array([95.0, 96.0, 94.0, 97.0, 95.0, 96.0, 95.0, 94.0])

    detector = PlateauDetector(min_consecutive_identical=5, min_duration_minutes=60.0)
    records = detector.screen_events(vals, times)

    assert len(records) == 0
