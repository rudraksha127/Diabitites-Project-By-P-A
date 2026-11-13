"""MIND-DM: Future Glucose Regression Target Generator.

Implements Task A1 continuous glucose target generation across approved horizons
(15, 30, 60 minutes) with strict temporal provenance.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.labeling.future_target_extraction import FutureTargetExtractor
from mind_dm.labeling.task_contract import LabelStatus


class GlucoseRegressionTargetGenerator:
    """Generates continuous regression targets for Task A1."""

    def __init__(
        self,
        horizons_minutes: List[float] = [15.0, 30.0, 60.0],
        tolerances_minutes: Optional[Dict[float, float]] = None,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
    ) -> None:
        self.horizons_minutes = horizons_minutes
        self.tolerances_minutes = tolerances_minutes or {15.0: 5.0, 30.0: 5.0, 60.0: 7.5}
        self.time_col = time_col
        self.value_col = value_col

    def generate_targets_for_index(
        self,
        df_future: pd.DataFrame,
        index_time: pd.Timestamp,
    ) -> Dict[str, Any]:
        """Extract regression targets across all configured horizons for a single index."""
        targets = {}

        for h in self.horizons_minutes:
            tol = self.tolerances_minutes.get(h, 5.0)
            res = FutureTargetExtractor.extract_point_target(
                df_future=df_future,
                index_time=index_time,
                horizon_minutes=h,
                tolerance_minutes=tol,
                time_col=self.time_col,
                value_col=self.value_col,
            )

            h_str = f"{int(h)}m"
            targets[f"target_glucose_{h_str}"] = res["target_value"]
            targets[f"target_time_{h_str}"] = res["target_time"]
            targets[f"target_delta_err_{h_str}"] = res["delta_error_minutes"]
            targets[f"target_status_{h_str}"] = res["label_status"].value
            targets[f"is_valid_{h_str}"] = res["is_valid"]

        return targets
