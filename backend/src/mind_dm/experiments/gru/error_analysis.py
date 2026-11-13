"""MIND-DM: GRU Error and Subgroup Analysis Module.
Prompt 20/54: Evaluates model errors across sequence lengths, glycemic variability, and observation patterns.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd


class GRUErrorAnalyzer:
    """Performs stratified subgroup error analysis on GRU predictions."""

    def __init__(self, output_dir: Path = Path("artifacts/experiments/p20")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def analyze_glycemic_variability_subgroups(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        low_threshold: float = 120.0,
        high_threshold: float = 180.0,
    ) -> Dict[str, Any]:
        """Stratifies test errors across Hypoglycemic/Euglycemic/Hyperglycemic reference ranges."""
        errors = np.abs(y_true - y_pred)

        mask_hypo = y_true < 70.0
        mask_eugly = (y_true >= 70.0) & (y_true <= low_threshold)
        mask_target = (y_true > low_threshold) & (y_true <= high_threshold)
        mask_hyper = y_true > high_threshold

        def get_subgroup_stats(mask: np.ndarray, name: str) -> Dict[str, Any]:
            n = int(np.sum(mask))
            if n == 0:
                return {"name": name, "n_samples": 0, "mae": None, "rmse": None}
            sub_err = errors[mask]
            sub_true = y_true[mask]
            sub_pred = y_pred[mask]
            mae = float(np.mean(sub_err))
            rmse = float(np.sqrt(np.mean((sub_true - sub_pred) ** 2)))
            return {
                "name": name,
                "n_samples": n,
                "mae": round(mae, 2),
                "rmse": round(rmse, 2),
            }

        return {
            "hypoglycemic_range": get_subgroup_stats(mask_hypo, "Hypoglycemia (<70 mg/dL)"),
            "low_normal_range": get_subgroup_stats(mask_eugly, "Low-Normal (70-120 mg/dL)"),
            "target_euglycemic_range": get_subgroup_stats(mask_target, "Target Euglycemia (120-180 mg/dL)"),
            "hyperglycemic_range": get_subgroup_stats(mask_hyper, "Hyperglycemia (>180 mg/dL)"),
        }

    @staticmethod
    def analyze_sequence_length_error(
        lengths: np.ndarray,
        y_true: np.ndarray,
        y_pred: np.ndarray,
    ) -> Dict[str, Any]:
        """Evaluates prediction error as a function of sequence valid length."""
        errors = np.abs(y_true - y_pred)
        median_len = np.median(lengths)

        short_mask = lengths <= median_len
        long_mask = lengths > median_len

        return {
            "short_sequences": {
                "threshold": f"<= {median_len} steps",
                "n_samples": int(np.sum(short_mask)),
                "mae": round(float(np.mean(errors[short_mask])), 2) if np.sum(short_mask) > 0 else None,
            },
            "long_sequences": {
                "threshold": f"> {median_len} steps",
                "n_samples": int(np.sum(long_mask)),
                "mae": round(float(np.mean(errors[long_mask])), 2) if np.sum(long_mask) > 0 else None,
            },
        }
