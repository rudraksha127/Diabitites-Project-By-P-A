"""MIND-DM: Masked Irregular Temporal Sequence Module (Representation B).

Constructs unified (X, M, Delta, S, Q) tensor representations for continuous
and irregular clinical sequences without zero-as-missing confusion.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.temporal.time_deltas import TimeDeltaCalculator


class MaskedIrregularSequenceBuilder:
    """Constructs Representation B: Aligned multi-channel arrays incorporating masks and time deltas."""

    @staticmethod
    def build_representation_b(
        df_sequence: pd.DataFrame,
        value_col: str = "glucose_canonical_value",
        time_col: str = "event_time",
        quality_col: str = "data_quality_status",
        time_unit: str = "minutes",
    ) -> Dict[str, Any]:
        """Construct Representation B for a single sequence.
        
        Returns:
            Dictionary with:
                - X: Observed values (float64, missing as NaN)
                - M: Binary observation mask (int32, 1=observed, 0=missing)
                - Delta: Elapsed time since prior valid observation (float64)
                - S: Typology state codes (int32)
                - Q: Quality status strings
                - timestamps: ISO string list
        """
        df_sorted = df_sequence.sort_values(time_col).reset_index(drop=True)
        n = len(df_sorted)

        raw_vals = df_sorted[value_col].to_numpy(dtype=np.float64)
        times = df_sorted[time_col].tolist()

        m = np.where(~np.isnan(raw_vals) & (raw_vals > 0.0), 1, 0).astype(np.int32)
        delta, is_first = TimeDeltaCalculator.calculate_variable_specific_deltas(
            timestamps=times, observation_mask=m, unit=time_unit
        )

        # State codes: 1 = PRESENT, 8 = SENSOR_GAP, 9 = SOURCE_FAILURE
        s = np.zeros(n, dtype=np.int32)
        for i in range(n):
            if m[i] == 1:
                s[i] = 1
            elif np.isnan(raw_vals[i]):
                s[i] = 8
            else:
                s[i] = 9

        quality_flags = df_sorted[quality_col].tolist() if quality_col in df_sorted.columns else ["VALID_OBSERVED"] * n

        return {
            "n_timesteps": n,
            "X": raw_vals,
            "M": m,
            "Delta": delta,
            "S": s,
            "Q": quality_flags,
            "is_first": is_first,
            "timestamps": [pd.to_datetime(t).isoformat() for t in times],
        }
