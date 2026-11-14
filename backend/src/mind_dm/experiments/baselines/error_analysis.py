"""MIND-DM: Baseline Error Analysis & Degradation Diagnostics.

Provides:
1. Prediction horizon degradation analysis.
2. Glycemic variability stratification (Low CV vs High CV).
3. Patient-level error distributions and outlier characterization.
"""

from typing import Any, Dict, List
import numpy as np
import pandas as pd
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class BaselineErrorAnalyzer:
    """Performs deep failure mode and error stratification analysis."""

    @staticmethod
    def analyze_horizon_degradation(results: List[Dict[str, Any]]) -> pd.DataFrame:
        """Measure performance decay across 15m, 30m, and 60m horizons."""
        rows = [r for r in results if r.get("task_id") == "TASK_A1"]
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        pivot = df.pivot_table(
            index=["dataset", "model_name"],
            columns="horizon_minutes",
            values="mae",
        ).reset_index()
        if 15 in pivot.columns and 60 in pivot.columns:
            pivot["decay_mae_60_vs_15"] = pivot[60] - pivot[15]
            pivot["decay_pct"] = (pivot["decay_mae_60_vs_15"] / pivot[15]) * 100.0
        return pivot

    @staticmethod
    def analyze_glucose_variability_stratification(
        df_feat: pd.DataFrame,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        cv_col: str = "cv_glucose",
        cv_threshold: float = 36.0,  # Clinical threshold for high glycemic variability (ADA)
    ) -> Dict[str, Any]:
        """Stratify errors by low glycemic variability (CV < 36%) vs high (CV >= 36%)."""
        if cv_col not in df_feat.columns:
            return {"error": f"{cv_col} not found"}

        cv_vals = df_feat[cv_col].to_numpy(dtype=float)
        low_mask = cv_vals < cv_threshold
        high_mask = cv_vals >= cv_threshold

        m_low = BaselineEvaluator.evaluate_regression(y_true[low_mask], y_pred[low_mask])
        m_high = BaselineEvaluator.evaluate_regression(y_true[high_mask], y_pred[high_mask])

        return {
            "low_variability_count": int(np.sum(low_mask)),
            "low_variability_mae": m_low["mae"],
            "low_variability_rmse": m_low["rmse"],
            "high_variability_count": int(np.sum(high_mask)),
            "high_variability_mae": m_high["mae"],
            "high_variability_rmse": m_high["rmse"],
            "variability_mae_ratio": round(m_high["mae"] / m_low["mae"], 2) if m_low["mae"] > 0 else np.nan,
        }

    @staticmethod
    def analyze_patient_level_distributions(
        df_labels: pd.DataFrame,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        patient_col: str = "patient_key",
    ) -> pd.DataFrame:
        """Compute per-patient error distributions to assess heterogeneity."""
        df_work = pd.DataFrame({
            patient_col: df_labels[patient_col].values,
            "y_true": y_true,
            "y_pred": y_pred,
            "abs_error": np.abs(y_true - y_pred),
            "sq_error": (y_true - y_pred) ** 2,
        })

        summary = df_work.groupby(patient_col).agg(
            n_samples=("y_true", "count"),
            mean_glucose=("y_true", "mean"),
            mae=("abs_error", "mean"),
            rmse=("sq_error", lambda x: float(np.sqrt(np.mean(x)))),
            median_ae=("abs_error", "median"),
            max_ae=("abs_error", "max"),
        ).reset_index()

        return summary
