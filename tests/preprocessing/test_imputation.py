"""Unit tests for baseline imputation methods and non-destructive guarantees."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.imputation.baseline_methods import BaselineImputer
from mind_dm.data_engineering.imputation.registry import ImputationStrategy, IMPUTATION_SPECIFICATIONS
from mind_dm.data_engineering.imputation.provenance import ImputationAuditRecord


class TestBaselineImputer:
    def test_forward_fill_within_gap(self):
        arr = np.array([100.0, np.nan, np.nan, 130.0, np.nan, np.nan, np.nan, 160.0])
        imputed, mask = BaselineImputer.forward_fill(arr, max_gap_steps=2)

        # Original array should remain untouched
        assert np.isnan(arr[1])
        assert np.isnan(arr[2])

        # Step 1 and 2 filled with 100.0
        assert imputed[1] == 100.0
        assert imputed[2] == 100.0
        assert mask[1] is True or mask[1] == 1
        assert mask[2] is True or mask[2] == 1

        # Step 4 and 5 filled with 130.0, but step 6 exceeds gap of 2 -> remains NaN
        assert imputed[4] == 130.0
        assert imputed[5] == 130.0
        assert np.isnan(imputed[6])
        assert mask[6] is False or mask[6] == 0

    def test_median_impute_with_training_median(self):
        arr = np.array([100.0, np.nan, 150.0, np.nan])
        imputed, mask = BaselineImputer.median_impute(arr, training_median=125.0)

        assert np.isnan(arr[1])
        assert imputed[1] == 125.0
        assert imputed[3] == 125.0
        assert mask[1] is True or mask[1] == 1
        assert mask[3] is True or mask[3] == 1
        assert mask[0] is False or mask[0] == 0

    def test_time_weighted_linear_interpolation(self):
        times = pd.date_range("2026-01-01 00:00", periods=5, freq="15min")
        arr = np.array([100.0, np.nan, 120.0, np.nan, 140.0])

        imputed, mask = BaselineImputer.time_weighted_linear_interpolation(
            values=arr,
            timestamps=times,
            max_gap_minutes=45.0,
        )

        assert np.isclose(imputed[1], 110.0)
        assert mask[1] is True or mask[1] == 1
        assert np.isclose(imputed[3], 130.0)
        assert mask[3] is True or mask[3] == 1


class TestImputationRegistry:
    def test_registry_strategies(self):
        assert ImputationStrategy.NONE.value == "NONE"
        assert ImputationStrategy.FORWARD_FILL.value == "FORWARD_FILL"
        assert ImputationStrategy.LINEAR_INTERPOLATION.value == "LINEAR_INTERPOLATION"
        assert ImputationStrategy.MEDIAN_MEAN.value == "MEDIAN_MEAN"
        assert ImputationStrategy.ITERATIVE_MICE.value == "ITERATIVE_MICE"

        default_spec = IMPUTATION_SPECIFICATIONS[ImputationStrategy.NONE]
        assert default_spec["is_default"] is True
