"""MIND-DM: Multi-Scale Time-Delta Representation Module.

Computes consecutive and variable-specific elapsed intervals across clinical event streams
in seconds, minutes, hours, and days without losing precision.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class TimeDeltaCalculator:
    """Calculates multi-scale consecutive and variable-specific time differences."""

    TIME_UNIT_DIVISORS = {
        "seconds": 1.0,
        "minutes": 60.0,
        "hours": 3600.0,
        "days": 86400.0,
    }

    @classmethod
    def calculate_consecutive_deltas(
        cls,
        timestamps: Union[List[datetime], pd.Series, np.ndarray],
        unit: str = "minutes",
    ) -> np.ndarray:
        """Compute consecutive step time differences Delta(t) = t_i - t_{i-1}.
        
        Args:
            timestamps: Array or Series of chronological datetimes.
            unit: 'seconds', 'minutes', 'hours', or 'days'.
            
        Returns:
            Float array of elapsed intervals (first index is 0.0).
        """
        dt_series = pd.Series(pd.to_datetime(timestamps))
        n = len(dt_series)
        deltas = np.zeros(n, dtype=np.float64)

        if n <= 1:
            return deltas

        divisor = cls.TIME_UNIT_DIVISORS.get(unit, 60.0)
        diff_sec = dt_series.diff().dt.total_seconds().fillna(0.0).to_numpy(copy=True)
        diff_sec[0] = 0.0  # First observation has no prior

        # Enforce non-negative constraint
        deltas = np.maximum(0.0, diff_sec / divisor)
        return deltas

    @classmethod
    def calculate_variable_specific_deltas(
        cls,
        timestamps: Union[List[datetime], pd.Series, np.ndarray],
        observation_mask: np.ndarray,
        unit: str = "minutes",
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Compute elapsed time since previous VALID observation of that specific variable.
        
        Returns:
            Tuple of (delta_array, is_first_observation_bool_array).
        """
        dt_series = pd.Series(pd.to_datetime(timestamps))
        n = len(dt_series)
        deltas = np.zeros(n, dtype=np.float64)
        is_first = np.zeros(n, dtype=bool)

        divisor = cls.TIME_UNIT_DIVISORS.get(unit, 60.0)
        last_valid_dt: Optional[pd.Timestamp] = None

        for i in range(n):
            t = dt_series.iloc[i]
            valid = bool(observation_mask[i] == 1)

            if pd.isna(t):
                deltas[i] = np.nan
                continue

            if last_valid_dt is None:
                deltas[i] = 0.0
                if valid:
                    is_first[i] = True
                    last_valid_dt = t
            else:
                elapsed_sec = (t - last_valid_dt).total_seconds()
                deltas[i] = max(0.0, elapsed_sec / divisor)
                if valid:
                    last_valid_dt = t

        return deltas, is_first

    @classmethod
    def convert_delta_units(cls, deltas: np.ndarray, from_unit: str, to_unit: str) -> np.ndarray:
        """Convert delta array across temporal scales without precision loss."""
        if from_unit == to_unit:
            return deltas.copy()
        sec_div = cls.TIME_UNIT_DIVISORS.get(from_unit, 60.0)
        target_div = cls.TIME_UNIT_DIVISORS.get(to_unit, 60.0)
        return deltas * (sec_div / target_div)
