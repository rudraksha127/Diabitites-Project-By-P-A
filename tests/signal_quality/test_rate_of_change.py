"""Unit tests for RateOfChangeDetector."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.signal_quality.rate_of_change import RateOfChangeDetector
from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus


def test_roc_normal_physiological():
    # Gradual rise of 1 mg/dL per 15 min (0.067 mg/dL/min)
    times = pd.date_range("2026-01-01 10:00", periods=5, freq="15min")
    vals = np.array([100.0, 101.0, 102.0, 103.0, 104.0])

    detector = RateOfChangeDetector(warning_rate_mg_dl_per_min=3.5)
    roc, records = detector.screen_events(vals, times)

    assert len(records) == 0
    assert np.all(np.abs(roc) < 0.2)


def test_roc_isolated_spike():
    # Point at index 2 jumps from 100 to 190 in 15m (6.0 mg/dL/min), then drops back to 102 in 15m (-5.87 mg/dL/min)
    times = pd.date_range("2026-01-01 10:00", periods=5, freq="15min")
    vals = np.array([100.0, 100.0, 190.0, 102.0, 103.0])

    detector = RateOfChangeDetector(warning_rate_mg_dl_per_min=3.5)
    roc, records = detector.screen_events(vals, times)

    assert len(records) >= 1
    spike_recs = [r for r in records if r.artefact_category == ArtefactCategory.CATEGORY_B_ISOLATED_SPIKE]
    assert len(spike_recs) >= 1
    assert spike_recs[0].is_true_extreme_protected is True


def test_roc_isolated_drop():
    # Point at index 2 drops from 120 to 50 in 15m (-4.67 mg/dL/min), then rebounds to 118 in 15m (+4.53 mg/dL/min)
    times = pd.date_range("2026-01-01 10:00", periods=5, freq="15min")
    vals = np.array([120.0, 120.0, 50.0, 118.0, 119.0])

    detector = RateOfChangeDetector(warning_rate_mg_dl_per_min=3.5)
    roc, records = detector.screen_events(vals, times)

    drop_recs = [r for r in records if r.artefact_category == ArtefactCategory.CATEGORY_C_ISOLATED_DROP]
    assert len(drop_recs) >= 1
    assert drop_recs[0].is_true_extreme_protected is True


def test_roc_sustained_physiological_change():
    # Genuine rapid postprandial rise: 100 -> 160 -> 220 -> 270 (sustained, not an isolated reversal)
    times = pd.date_range("2026-01-01 10:00", periods=4, freq="15min")
    vals = np.array([100.0, 160.0, 220.0, 270.0])  # +4.0 mg/dL/min

    detector = RateOfChangeDetector(warning_rate_mg_dl_per_min=3.5, artefact_rate_mg_dl_per_min=5.0)
    roc, records = detector.screen_events(vals, times)

    # Should be flagged as physiological rapid change, NOT deleted or confirmed failure
    for r in records:
        assert r.is_true_extreme_protected is True
