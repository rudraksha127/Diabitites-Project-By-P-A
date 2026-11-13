"""MIND-DM: Multi-Scale Temporal Feature Encoding Module.

Computes cyclical, relative, continuous, and logarithmic temporal representations
for downstream neural sequence architectures.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class TemporalEncoder:
    """Computes stateless temporal encodings preserving absolute and relative time dynamics."""

    @staticmethod
    def encode_time_of_day_cyclical(timestamps: Union[List[datetime], pd.Series]) -> Tuple[np.ndarray, np.ndarray]:
        """Compute sinusoidal cyclical encodings for hour of the day (24-hour cycle).
        
        Returns:
            Tuple of (sin_hour, cos_hour) bounded in [-1.0, 1.0].
        """
        dt_series = pd.Series(pd.to_datetime(timestamps))
        fractional_hours = dt_series.dt.hour + dt_series.dt.minute / 60.0 + dt_series.dt.second / 3600.0
        angles = (2.0 * np.pi * fractional_hours) / 24.0

        sin_hour = np.sin(angles).to_numpy()
        cos_hour = np.cos(angles).to_numpy()
        return sin_hour, cos_hour

    @staticmethod
    def encode_day_of_week_cyclical(timestamps: Union[List[datetime], pd.Series]) -> Tuple[np.ndarray, np.ndarray]:
        """Compute sinusoidal cyclical encodings for day of the week (7-day cycle).
        
        Returns:
            Tuple of (sin_dow, cos_dow) bounded in [-1.0, 1.0].
        """
        dt_series = pd.Series(pd.to_datetime(timestamps))
        if hasattr(dt_series.dt, "day_of_week"):
            dows = dt_series.dt.day_of_week
        else:
            dows = dt_series.dt.dayofweek  # 0 = Monday, 6 = Sunday
        angles = (2.0 * np.pi * dows) / 7.0

        sin_dow = np.sin(angles).to_numpy()
        cos_dow = np.cos(angles).to_numpy()
        return sin_dow, cos_dow

    @staticmethod
    def encode_relative_time_from_index(
        timestamps: Union[List[datetime], pd.Series],
        index_timestamp: pd.Timestamp,
        unit: str = "minutes",
    ) -> np.ndarray:
        """Compute non-positive relative time offset from prediction cutoff t0: t_rel = t - t0 <= 0."""
        dt_series = pd.Series(pd.to_datetime(timestamps))
        t0 = pd.to_datetime(index_timestamp)

        diff_sec = (dt_series - t0).dt.total_seconds().to_numpy()
        divisors = {"seconds": 1.0, "minutes": 60.0, "hours": 3600.0, "days": 86400.0}
        divisor = divisors.get(unit, 60.0)

        # In a historical lookback window, relative time must be <= 0
        return diff_sec / divisor

    @staticmethod
    def encode_log_transformed_deltas(deltas: np.ndarray) -> np.ndarray:
        """Apply log1p transformation to stabilize wide-range elapsed time deltas: log(1 + Delta)."""
        valid_deltas = np.maximum(0.0, deltas)
        return np.log1p(valid_deltas)

    @classmethod
    def generate_full_temporal_feature_matrix(
        cls,
        timestamps: Union[List[datetime], pd.Series],
        deltas: np.ndarray,
        index_timestamp: pd.Timestamp,
    ) -> pd.DataFrame:
        """Assemble all continuous temporal features into a standardized DataFrame."""
        sin_hr, cos_hr = cls.encode_time_of_day_cyclical(timestamps)
        sin_dow, cos_dow = cls.encode_day_of_week_cyclical(timestamps)
        rel_time_min = cls.encode_relative_time_from_index(timestamps, index_timestamp, unit="minutes")
        log_delta = cls.encode_log_transformed_deltas(deltas)

        return pd.DataFrame({
            "delta_minutes": deltas,
            "log_delta_minutes": log_delta,
            "relative_time_to_index_minutes": rel_time_min,
            "sin_time_of_day": sin_hr,
            "cos_time_of_day": cos_hr,
            "sin_day_of_week": sin_dow,
            "cos_day_of_week": cos_dow,
        })
