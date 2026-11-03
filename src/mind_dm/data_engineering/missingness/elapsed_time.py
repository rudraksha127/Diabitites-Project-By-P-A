"""MIND-DM: Elapsed-Time Computation Module.

Computes time-since-last-valid-observation Delta(i, t, d) using actual
chronological timestamp differences without inventing synthetic temporal intervals.
"""

from datetime import datetime, date
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class ElapsedTimeCalculator:
    """Calculates chronological elapsed time Delta(i, t, d) since prior valid measurement."""

    @staticmethod
    def calculate_cgm_elapsed_time(
        timestamps: Union[List[datetime], pd.Series, np.ndarray],
        mask: np.ndarray,
        time_unit: str = "minutes",
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Compute elapsed time Delta since prior valid observation for a single time series.
        
        Args:
            timestamps: Array or Series of observation datetimes.
            mask: Binary observation mask M(i, t, d).
            time_unit: 'minutes' or 'hours' or 'days'.
            
        Returns:
            Tuple of:
                - delta: Float array of elapsed time from last valid measurement.
                - is_first: Boolean array indicating whether this is the first valid observation.
        """
        n = len(timestamps)
        delta = np.zeros(n, dtype=np.float64)
        is_first = np.zeros(n, dtype=bool)

        dt_series = pd.Series(pd.to_datetime(timestamps))
        last_valid_dt: Optional[pd.Timestamp] = None

        unit_divisors = {
            "seconds": 1.0,
            "minutes": 60.0,
            "hours": 3600.0,
            "days": 86400.0,
        }
        divisor = unit_divisors.get(time_unit, 60.0)

        for i in range(n):
            curr_dt = dt_series.iloc[i]
            is_valid = bool(mask[i] == 1)

            if pd.isna(curr_dt):
                delta[i] = np.nan
                continue

            if last_valid_dt is None:
                # First observation or no previous valid observation
                delta[i] = 0.0
                if is_valid:
                    is_first[i] = True
                    last_valid_dt = curr_dt
            else:
                elapsed_sec = (curr_dt - last_valid_dt).total_seconds()
                # Ensure non-negative elapsed time
                delta[i] = max(0.0, elapsed_sec / divisor)
                if is_valid:
                    last_valid_dt = curr_dt

        return delta, is_first

    @staticmethod
    def calculate_multivariate_patient_elapsed_time(
        df: pd.DataFrame,
        patient_col: str,
        time_col: str,
        variable_masks: Dict[str, np.ndarray],
        time_unit: str = "minutes",
    ) -> Dict[str, np.ndarray]:
        """Calculate elapsed times grouped by patient key for multiple variables.
        
        Returns:
            Dictionary mapping variable name to aligned delta array.
        """
        n = len(df)
        res_deltas: Dict[str, np.ndarray] = {
            var: np.zeros(n, dtype=np.float64) for var in variable_masks
        }

        # Group by patient to prevent cross-patient temporal leakage
        for pat_id, group_indices in df.groupby(patient_col).groups.items():
            idx_list = np.asarray(group_indices)
            sub_times = df.loc[idx_list, time_col]

            for var, mask in variable_masks.items():
                sub_mask = mask[idx_list]
                d, _ = ElapsedTimeCalculator.calculate_cgm_elapsed_time(
                    timestamps=sub_times, mask=sub_mask, time_unit=time_unit
                )
                res_deltas[var][idx_list] = d

        return res_deltas
