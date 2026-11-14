"""Unit tests for continuous glucose regression target extraction."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.labeling.future_target_extraction import FutureTargetExtractor
from mind_dm.labeling.regression_targets import GlucoseRegressionTargetGenerator
from mind_dm.labeling.task_contract import LabelStatus


class TestGlucoseRegressionTargets:
    def test_extract_point_target_within_tolerance(self):
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        df_future = pd.DataFrame({
            "event_time": pd.to_datetime([
                "2026-01-01 12:14:00",  # -1 min from 15m
                "2026-01-01 12:31:00",  # +1 min from 30m
                "2026-01-01 13:00:00",  # exact 60m
            ]),
            "glucose_canonical_value": [115.0, 130.0, 145.0],
        })

        # Test 15m horizon
        res_15 = FutureTargetExtractor.extract_point_target(
            df_future=df_future,
            index_time=index_time,
            horizon_minutes=15.0,
            tolerance_minutes=5.0,
        )
        assert res_15["is_valid"] is True
        assert np.isclose(res_15["target_value"], 115.0)
        assert np.isclose(res_15["delta_error_minutes"], -1.0)
        assert res_15["label_status"] == LabelStatus.VALID_POSITIVE

        # Test 30m horizon
        res_30 = FutureTargetExtractor.extract_point_target(
            df_future=df_future,
            index_time=index_time,
            horizon_minutes=30.0,
            tolerance_minutes=5.0,
        )
        assert res_30["is_valid"] is True
        assert np.isclose(res_30["target_value"], 130.0)
        assert np.isclose(res_30["delta_error_minutes"], 1.0)

        # Test 60m horizon
        res_60 = FutureTargetExtractor.extract_point_target(
            df_future=df_future,
            index_time=index_time,
            horizon_minutes=60.0,
            tolerance_minutes=5.0,
        )
        assert res_60["is_valid"] is True
        assert np.isclose(res_60["target_value"], 145.0)
        assert np.isclose(res_60["delta_error_minutes"], 0.0)

    def test_missing_target_beyond_tolerance_no_interpolation(self):
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        df_future = pd.DataFrame({
            "event_time": pd.to_datetime([
                "2026-01-01 12:05:00",  # 10 min early (outside +/- 3m tol)
                "2026-01-01 12:25:00",  # 10 min late (outside +/- 3m tol)
            ]),
            "glucose_canonical_value": [110.0, 130.0],
        })

        res = FutureTargetExtractor.extract_point_target(
            df_future=df_future,
            index_time=index_time,
            horizon_minutes=15.0,
            tolerance_minutes=3.0,
        )
        # MUST NOT interpolate 120.0!
        assert res["is_valid"] is False
        assert np.isnan(res["target_value"])
        assert res["label_status"] == LabelStatus.INSUFFICIENT_OBSERVATION

    def test_censored_session_termination(self):
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        df_future = pd.DataFrame({
            "event_time": pd.to_datetime([
                "2026-01-01 12:15:00",
            ]),
            "glucose_canonical_value": [120.0],
        })

        # Horizon 60m requested, but telemetry stops at 12:15
        res = FutureTargetExtractor.extract_point_target(
            df_future=df_future,
            index_time=index_time,
            horizon_minutes=60.0,
            tolerance_minutes=5.0,
        )
        assert res["is_valid"] is False
        assert res["label_status"] == LabelStatus.CENSORED

    def test_trajectory_vector_extraction(self):
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        df_future = pd.DataFrame({
            "event_time": pd.to_datetime([
                "2026-01-01 12:15:00",
                "2026-01-01 12:30:00",
                "2026-01-01 12:45:00",
                "2026-01-01 13:00:00",
            ]),
            "glucose_canonical_value": [100.0, 105.0, 110.0, 115.0],
        })

        res = FutureTargetExtractor.extract_trajectory_vector(
            df_future=df_future,
            index_time=index_time,
            horizons_minutes=[15.0, 30.0, 45.0, 60.0],
        )
        assert res["is_complete"] is True
        assert len(res["trajectory_vector"]) == 4
        assert np.array_equal(res["trajectory_vector"], [100.0, 105.0, 110.0, 115.0])
