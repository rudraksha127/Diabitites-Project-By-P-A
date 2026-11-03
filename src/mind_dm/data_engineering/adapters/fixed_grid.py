"""MIND-DM: Adapter 6 — Optional Fixed-Grid Resampling Adapter.

Discretizes irregular continuous time series onto a uniform grid with explicit
unobserved masks and strict non-interpolation guarantees.

CRITICAL INVARIANT: Disabled by default. Only enabled when explicitly approved
by an experimental configuration.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.data_engineering.temporal.fixed_grid_adapter import FixedGridAdapter


class FixedGridModelAdapter:
    """Provides uniform temporal discretization without artificial value imputation."""

    def __init__(
        self,
        grid_step_minutes: float = 15.0,
        multiple_values_policy: str = "last",
        enabled: bool = False,
    ) -> None:
        self.adapter = FixedGridAdapter(
            target_frequency_minutes=grid_step_minutes,
            multiple_values_policy=multiple_values_policy,
            enabled=enabled,
        )

    def discretize_sequence(
        self,
        df_sequence: pd.DataFrame,
        start_time: pd.Timestamp,
        end_time: pd.Timestamp,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
    ) -> Dict[str, Any]:
        """Align sequence observations to uniform regular grid slots."""
        return self.adapter.adapt_to_grid(
            df_sequence=df_sequence,
            start_time=start_time,
            end_time=end_time,
            time_col=time_col,
            value_col=value_col,
        )
