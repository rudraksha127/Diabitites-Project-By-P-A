"""MIND-DM: Optional Fixed-Grid Resampling Adapter (Representation C).

Discretizes irregular continuous time series onto a uniform temporal grid with
explicit unobserved masks, strict non-interpolation, and multi-value aggregation.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class FixedGridAdapter:
    """Discretizes irregular continuous observations onto a regular temporal grid.
    
    CRITICAL: This adapter is DISABLED by default. It never interpolates missing values.
    """

    def __init__(
        self,
        target_frequency_minutes: float = 15.0,
        multiple_values_policy: str = "last",
        enabled: bool = False,
    ) -> None:
        self.target_freq_min = target_frequency_minutes
        self.mult_val_policy = multiple_values_policy
        self.enabled = enabled

    def adapt_to_grid(
        self,
        df_sequence: pd.DataFrame,
        start_time: pd.Timestamp,
        end_time: pd.Timestamp,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
    ) -> Dict[str, Any]:
        """Align sequence observations to uniform regular grid slots.
        
        Args:
            df_sequence: Input sequence DataFrame.
            start_time: Grid start timestamp.
            end_time: Grid end timestamp.
            time_col: Column with timestamps.
            value_col: Column with measured values.
            
        Returns:
            Dictionary with:
                - grid_timestamps: Regular grid timestamps
                - X_grid: Binned observed values (NaN for unobserved slots, NO interpolation)
                - M_grid: Binary grid observation mask (1=observed, 0=empty)
                - original_timestamps: Retained source timestamps for mapped observations
                - bin_counts: Number of raw observations mapped to each grid slot
        """
        freq_str = f"{int(self.target_freq_min)}min" if self.target_freq_min >= 1.0 else f"{int(self.target_freq_min*60)}s"
        grid_index = pd.date_range(start=start_time, end=end_time, freq=freq_str)
        n_slots = len(grid_index)

        x_grid = np.full(n_slots, np.nan, dtype=np.float64)
        m_grid = np.zeros(n_slots, dtype=np.int32)
        orig_times: List[Optional[str]] = [None] * n_slots
        bin_counts = np.zeros(n_slots, dtype=np.int32)

        if len(df_sequence) == 0:
            return {
                "grid_timestamps": [t.isoformat() for t in grid_index],
                "X_grid": x_grid,
                "M_grid": m_grid,
                "original_timestamps": orig_times,
                "bin_counts": bin_counts,
                "multiple_value_collisions": 0,
            }

        # Map each raw observation to nearest or floor grid slot
        raw_times = pd.to_datetime(df_sequence[time_col])
        raw_vals = df_sequence[value_col].to_numpy(dtype=np.float64)

        slot_values: Dict[int, List[float]] = {i: [] for i in range(n_slots)}
        slot_orig_times: Dict[int, List[pd.Timestamp]] = {i: [] for i in range(n_slots)}

        for raw_t, raw_v in zip(raw_times, raw_vals):
            if pd.isna(raw_t) or pd.isna(raw_v):
                continue
            # Find closest slot within half interval
            diffs = np.abs((grid_index - raw_t).total_seconds())
            best_slot = int(np.argmin(diffs))
            if diffs[best_slot] <= (self.target_freq_min * 60.0 / 2.0):
                slot_values[best_slot].append(raw_v)
                slot_orig_times[best_slot].append(raw_t)

        collisions = 0
        for slot in range(n_slots):
            vals = slot_values[slot]
            cnt = len(vals)
            bin_counts[slot] = cnt
            if cnt > 0:
                m_grid[slot] = 1
                if cnt > 1:
                    collisions += (cnt - 1)
                if self.mult_val_policy == "mean":
                    x_grid[slot] = float(np.mean(vals))
                elif self.mult_val_policy == "first":
                    x_grid[slot] = vals[0]
                else:  # default 'last'
                    x_grid[slot] = vals[-1]
                orig_times[slot] = slot_orig_times[slot][-1].isoformat()

        return {
            "grid_timestamps": [t.isoformat() for t in grid_index],
            "X_grid": x_grid,
            "M_grid": m_grid,
            "original_timestamps": orig_times,
            "bin_counts": bin_counts,
            "multiple_value_collisions": collisions,
        }
