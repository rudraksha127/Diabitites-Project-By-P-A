"""MIND-DM: Non-Destructive Baseline Imputation Methods.

Executes baseline imputation algorithms while preserving original raw observations
and generating explicit imputation masks for experimental auditing.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class BaselineImputer:
    """Provides non-destructive baseline imputation methods for comparative research."""

    @staticmethod
    def forward_fill(
        values: np.ndarray,
        max_gap_steps: int = 2,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Apply last observation carried forward (LOCF) within max_gap_steps.
        
        Args:
            values: Array of numeric observations (containing NaNs).
            max_gap_steps: Maximum consecutive missing steps permitted to fill (e.g. 2 steps = 30 min on 15m grid).
            
        Returns:
            Tuple of:
                - imputed_values: New array with filled positions
                - was_imputed_mask: Boolean array (True where value was imputed)
        """
        imputed = values.copy()
        was_imputed = np.zeros(len(values), dtype=bool)

        last_valid = np.nan
        gap_count = 0

        for i in range(len(values)):
            v = values[i]
            if not np.isnan(v):
                last_valid = v
                gap_count = 0
            else:
                gap_count += 1
                if not np.isnan(last_valid) and gap_count <= max_gap_steps:
                    imputed[i] = last_valid
                    was_imputed[i] = True

        return imputed, was_imputed

    @staticmethod
    def time_weighted_linear_interpolation(
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series],
        max_gap_minutes: float = 45.0,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Apply linear interpolation bounded by elapsed time gap.
        
        CRITICAL: Strictly permitted only for retrospective analysis.
        """
        imputed = values.copy()
        was_imputed = np.zeros(len(values), dtype=bool)
        dt_series = pd.Series(pd.to_datetime(timestamps))

        series = pd.Series(values, index=dt_series)
        interpolated = series.interpolate(method="time", limit_area="inside")

        # Find filled locations
        orig_nan = np.isnan(values)
        new_valid = ~interpolated.isna().to_numpy()

        for i in range(len(values)):
            if orig_nan[i] and new_valid[i]:
                # Check surrounding gap size
                prev_valid_idx = i - 1
                while prev_valid_idx >= 0 and np.isnan(values[prev_valid_idx]):
                    prev_valid_idx -= 1
                next_valid_idx = i + 1
                while next_valid_idx < len(values) and np.isnan(values[next_valid_idx]):
                    next_valid_idx += 1

                if prev_valid_idx >= 0 and next_valid_idx < len(values):
                    t_gap = (dt_series.iloc[next_valid_idx] - dt_series.iloc[prev_valid_idx]).total_seconds() / 60.0
                    if t_gap <= max_gap_minutes:
                        imputed[i] = float(interpolated.iloc[i])
                        was_imputed[i] = True

        return imputed, was_imputed

    @staticmethod
    def median_impute(
        values: np.ndarray,
        training_median: float,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Replace missing values with frozen training set median."""
        imputed = values.copy()
        was_imputed = np.isnan(values)
        imputed[was_imputed] = training_median
        return imputed, was_imputed
