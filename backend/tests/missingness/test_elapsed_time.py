"""Unit tests for Elapsed Time Calculation Delta(i, t, d).

Verifies chronological interval calculations, accumulation across missing runs,
and patient grouping integrity.
"""

from datetime import datetime
import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.missingness.elapsed_time import ElapsedTimeCalculator


class TestElapsedTimeCalculator:
    """Test suite for ElapsedTimeCalculator."""

    def test_cgm_regular_grid_elapsed_time(self):
        times = [
            datetime(2021, 7, 30, 10, 0),
            datetime(2021, 7, 30, 10, 15),
            datetime(2021, 7, 30, 10, 30),
        ]
        mask = np.array([1, 1, 1])
        delta, is_first = ElapsedTimeCalculator.calculate_cgm_elapsed_time(times, mask, time_unit="minutes")

        assert is_first[0] is True or is_first[0] == 1
        assert delta[0] == 0.0
        assert delta[1] == 15.0
        assert delta[2] == 15.0

    def test_cgm_accumulated_elapsed_time_across_gap(self):
        # Point 1: 10:00 (Observed)
        # Point 2: 10:15 (Missing) -> Delta from 10:00 is 15 min
        # Point 3: 10:30 (Missing) -> Delta from 10:00 is 30 min
        # Point 4: 10:45 (Observed) -> Delta from 10:00 is 45 min
        # Point 5: 11:00 (Observed) -> Delta from 10:45 is 15 min
        times = [
            datetime(2021, 7, 30, 10, 0),
            datetime(2021, 7, 30, 10, 15),
            datetime(2021, 7, 30, 10, 30),
            datetime(2021, 7, 30, 10, 45),
            datetime(2021, 7, 30, 11, 0),
        ]
        mask = np.array([1, 0, 0, 1, 1])
        delta, _ = ElapsedTimeCalculator.calculate_cgm_elapsed_time(times, mask, time_unit="minutes")

        assert delta[0] == 0.0
        assert delta[1] == 15.0
        assert delta[2] == 30.0
        assert delta[3] == 45.0
        assert delta[4] == 15.0

    def test_concurrent_observations_same_timestamp(self):
        times = [
            datetime(2021, 7, 30, 10, 0),
            datetime(2021, 7, 30, 10, 0),  # Concurrent reading
        ]
        mask = np.array([1, 1])
        delta, _ = ElapsedTimeCalculator.calculate_cgm_elapsed_time(times, mask, time_unit="minutes")

        assert delta[0] == 0.0
        assert delta[1] == 0.0

    def test_multivariate_patient_grouping(self):
        df = pd.DataFrame({
            "patient_key": ["PAT_1", "PAT_1", "PAT_2", "PAT_2"],
            "event_time": [
                datetime(2021, 7, 30, 10, 0),
                datetime(2021, 7, 30, 10, 15),
                datetime(2021, 7, 30, 14, 0),
                datetime(2021, 7, 30, 14, 30),
            ],
        })
        masks = {"cgm": np.array([1, 1, 1, 1])}
        deltas = ElapsedTimeCalculator.calculate_multivariate_patient_elapsed_time(
            df, patient_col="patient_key", time_col="event_time", variable_masks=masks, time_unit="minutes"
        )

        # PAT_1 should have 0.0, 15.0
        assert deltas["cgm"][0] == 0.0
        assert deltas["cgm"][1] == 15.0
        # PAT_2 should have 0.0, 30.0 (NOT elapsed from PAT_1's 10:15 time!)
        assert deltas["cgm"][2] == 0.0
        assert deltas["cgm"][3] == 30.0
