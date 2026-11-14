"""MIND-DM: Baseline Comparison & Leaderboard Management.

Compiles, formats, and ranks baseline experimental results across tasks.
"""

from typing import Any, Dict, List
import pandas as pd


class BaselineComparisonManager:
    """Manages baseline performance comparisons and leaderboards."""

    @staticmethod
    def build_track_a_regression_leaderboard(results: List[Dict[str, Any]]) -> pd.DataFrame:
        """Filter and format Track A continuous forecasting leaderboard."""
        rows = [r for r in results if r.get("track") == "track_a" and r.get("task_id") == "TASK_A1"]
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        cols = ["dataset", "horizon_minutes", "model_name", "mae", "rmse", "r2", "clarke_zone_a_pct", "ci_95_mae"]
        avail_cols = [c for c in cols if c in df.columns]
        return df[avail_cols].sort_values(by=["dataset", "horizon_minutes", "mae"])

    @staticmethod
    def build_track_a_classification_leaderboard(results: List[Dict[str, Any]]) -> pd.DataFrame:
        """Filter and format Track A event classification leaderboard."""
        rows = [r for r in results if r.get("track") == "track_a" and r.get("task_id") in ["TASK_A3", "TASK_A4"]]
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        cols = ["dataset", "task_id", "event_type", "horizon_minutes", "model_name", "prevalence_pct", "auroc", "auprc", "f1_score", "brier_score"]
        avail_cols = [c for c in cols if c in df.columns]
        return df[avail_cols].sort_values(by=["dataset", "task_id", "horizon_minutes", "auprc"], ascending=[True, True, True, False])

    @staticmethod
    def build_track_b_classification_leaderboard(results: List[Dict[str, Any]]) -> pd.DataFrame:
        """Filter and format Track B classification leaderboard (Model A vs Model B)."""
        rows = [r for r in results if r.get("track") == "track_b"]
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        cols = ["task_id", "model_variant", "model_name", "n_features", "prevalence_pct", "auroc", "auprc", "f1_score", "brier_score", "ci_95_auprc"]
        avail_cols = [c for c in cols if c in df.columns]
        return df[avail_cols].sort_values(by=["task_id", "model_variant", "auprc"], ascending=[True, True, False])
