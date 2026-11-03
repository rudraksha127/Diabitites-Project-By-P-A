"""
MIND-DM Error Analysis & Clinical Stratification Engine for Boosting Models
Prompt 17/54: Evaluates error patterns across prediction horizons, glycemic variability,
and glycemic control strata to identify failure modes and clinical vulnerabilities.
"""

from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd


class BoostingErrorAnalyzer:
    """
    Performs comprehensive clinical and statistical error analysis on boosting model predictions.
    """

    def __init__(self):
        pass

    def analyze_horizon_decay(
        self,
        results_by_horizon: Dict[int, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyzes performance degradation as prediction horizon extends (15m -> 30m -> 60m).
        Computes absolute degradation and percentage degradation across models.
        """
        decay_summary = {}
        horizons = sorted(results_by_horizon.keys())
        if not horizons:
            return decay_summary

        base_h = horizons[0]
        for model in ["xgboost", "catboost", "lightgbm"]:
            decay_summary[model] = {
                "horizons": horizons,
                "mae_by_horizon": [results_by_horizon[h][model]["mae"] for h in horizons if model in results_by_horizon[h]],
                "rmse_by_horizon": [results_by_horizon[h][model]["rmse"] for h in horizons if model in results_by_horizon[h]],
            }
            if len(horizons) > 1 and len(decay_summary[model]["mae_by_horizon"]) == len(horizons):
                base_mae = decay_summary[model]["mae_by_horizon"][0]
                decay_summary[model]["mae_decay_pct"] = [
                    float((mae - base_mae) / (base_mae + 1e-6) * 100.0)
                    for mae in decay_summary[model]["mae_by_horizon"]
                ]
        return decay_summary

    def analyze_glycemic_variability_strata(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        cv_values: np.ndarray,
        cv_threshold: float = 36.0
    ) -> Dict[str, Any]:
        """
        Stratifies errors by glycemic variability:
        - Low/Stable Glycemic Variability: CV < 36.0%
        - High/Unstable Glycemic Variability: CV >= 36.0%
        """
        y_true = np.asarray(y_true, dtype=float)
        y_pred = np.asarray(y_pred, dtype=float)
        cv_values = np.asarray(cv_values, dtype=float)

        low_cv_mask = cv_values < cv_threshold
        high_cv_mask = cv_values >= cv_threshold

        def compute_stratum_metrics(mask: np.ndarray) -> Dict[str, float]:
            if np.sum(mask) == 0:
                return {"n_samples": 0, "mae": 0.0, "rmse": 0.0, "mape": 0.0}
            t = y_true[mask]
            p = y_pred[mask]
            mae = float(np.mean(np.abs(t - p)))
            rmse = float(np.sqrt(np.mean((t - p) ** 2)))
            mape = float(np.mean(np.abs(t - p) / (np.maximum(t, 10.0))) * 100.0)
            return {
                "n_samples": int(np.sum(mask)),
                "mae": round(mae, 4),
                "rmse": round(rmse, 4),
                "mape": round(mape, 4),
            }

        return {
            "cv_threshold_pct": cv_threshold,
            "stable_glycemia_cv_under_36": compute_stratum_metrics(low_cv_mask),
            "unstable_glycemia_cv_over_36": compute_stratum_metrics(high_cv_mask),
        }

    def analyze_glycemic_regions(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray
    ) -> Dict[str, Any]:
        """
        Stratifies error performance across physiological glucose zones:
        - Hypoglycemia: < 70 mg/dL
        - Euglycemia: 70 - 180 mg/dL
        - Hyperglycemia: > 180 mg/dL
        """
        y_true = np.asarray(y_true, dtype=float)
        y_pred = np.asarray(y_pred, dtype=float)

        hypo_mask = y_true < 70.0
        eugly_mask = (y_true >= 70.0) & (y_true <= 180.0)
        hyper_mask = y_true > 180.0

        def region_stats(mask: np.ndarray) -> Dict[str, float]:
            if np.sum(mask) == 0:
                return {"count": 0, "mae": 0.0, "bias": 0.0}
            t = y_true[mask]
            p = y_pred[mask]
            return {
                "count": int(np.sum(mask)),
                "mae": round(float(np.mean(np.abs(t - p))), 4),
                "bias": round(float(np.mean(p - t)), 4),  # positive = overprediction
            }

        return {
            "hypoglycemia_zone": region_stats(hypo_mask),
            "euglycemia_zone": region_stats(eugly_mask),
            "hyperglycemia_zone": region_stats(hyper_mask),
        }

    def analyze_feature_importances(
        self,
        models_dict: Dict[str, Any],
        feature_names: List[str],
        top_k: int = 15
    ) -> Dict[str, Any]:
        """
        Aggregates and ranks normalized feature importances across boosting algorithms.
        """
        summary = {}
        for name, model in models_dict.items():
            if hasattr(model, "get_feature_importances"):
                imp = model.get_feature_importances(feature_names)
                # Sort descending
                sorted_imp = sorted(imp.items(), key=lambda x: x[1], reverse=True)[:top_k]
                summary[name] = [{"feature": f, "importance": round(v, 5)} for f, v in sorted_imp]
        return summary
