"""Unit tests for RobustStatisticsDetector."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.signal_quality.robust_statistics import RobustStatisticsDetector


def test_hampel_no_outliers():
    times = pd.date_range("2026-01-01 10:00", periods=10, freq="15min")
    vals = np.array([110, 112, 111, 113, 110, 112, 111, 114, 112, 111], dtype=np.float64)

    detector = RobustStatisticsDetector(window_points=7, sigma_threshold=3.5)
    meds, mads, records = detector.screen_events(vals, times)

    assert len(records) == 0
    assert len(meds) == 10
    assert len(mads) == 10


def test_hampel_isolated_outlier():
    times = pd.date_range("2026-01-01 10:00", periods=9, freq="15min")
    vals = np.array([100, 102, 101, 100, 250, 101, 100, 102, 101], dtype=np.float64)

    detector = RobustStatisticsDetector(window_points=7, sigma_threshold=3.5)
    meds, mads, records = detector.screen_events(vals, times)

    assert len(records) == 1
    assert records[0].supporting_evidence["raw_value"] == 250.0
    assert records[0].is_true_extreme_protected is True
