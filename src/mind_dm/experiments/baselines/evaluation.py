"""MIND-DM: Comprehensive Evaluation Metrics & Statistical Verification Suite.

Implements:
1. Continuous regression metrics: MAE, RMSE, MSE, R^2, Median Absolute Error, Clarke EGA.
2. Binary classification metrics: Confusion Matrix, Accuracy, Precision, Recall, Specificity, F1, AUROC, AUPRC, Brier Score.
3. Preliminary calibration diagnostics: Expected Calibration Error (ECE) and reliability deciles.
4. Patient-level clustered bootstrap for 95% empirical confidence intervals.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    auc,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    log_loss,
    mean_absolute_error,
    mean_squared_error,
    median_absolute_error,
    precision_recall_curve,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


class BaselineEvaluator:
    """Standardized statistical evaluation suite for regression and classification."""

    @staticmethod
    def evaluate_regression(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        units: str = "mg/dL",
    ) -> Dict[str, Any]:
        """Compute comprehensive continuous trajectory forecasting metrics."""
        y_t = np.asarray(y_true, dtype=float)
        y_p = np.asarray(y_pred, dtype=float)

        mask = (~np.isnan(y_t)) & (~np.isnan(y_p))
        if np.sum(mask) == 0:
            return {
                "n_samples": 0,
                "mae": np.nan,
                "rmse": np.nan,
                "mse": np.nan,
                "r2": np.nan,
                "median_ae": np.nan,
                "clarke_ega_zone_a_pct": np.nan,
                "clarke_ega_zone_b_pct": np.nan,
                "units": units,
            }

        yt_clean = y_t[mask]
        yp_clean = y_p[mask]

        mae = float(mean_absolute_error(yt_clean, yp_clean))
        mse = float(mean_squared_error(yt_clean, yp_clean))
        rmse = float(np.sqrt(mse))
        r2 = float(r2_score(yt_clean, yp_clean)) if len(yt_clean) > 1 and np.var(yt_clean) > 1e-6 else 0.0
        med_ae = float(median_absolute_error(yt_clean, yp_clean))

        # Clarke Error Grid Analysis (simplified Zones A, B for glucose)
        zone_a, zone_b = BaselineEvaluator._compute_clarke_ega(yt_clean, yp_clean)

        return {
            "n_samples": int(len(yt_clean)),
            "mae": round(mae, 4),
            "rmse": round(rmse, 4),
            "mse": round(mse, 4),
            "r2": round(r2, 4),
            "median_ae": round(med_ae, 4),
            "clarke_ega_zone_a_pct": round(zone_a, 2),
            "clarke_ega_zone_b_pct": round(zone_b, 2),
            "units": units,
        }

    @staticmethod
    def _compute_clarke_ega(y_true: np.ndarray, y_pred: np.ndarray) -> Tuple[float, float]:
        """Evaluate percentage in Clarke Error Grid Zone A and Zone B."""
        n = len(y_true)
        if n == 0:
            return 0.0, 0.0

        zone_a = 0
        zone_b = 0

        for yt, yp in zip(y_true, y_pred):
            # Zone A: within 20% or both <= 70
            if (yt <= 70 and yp <= 70) or (abs(yp - yt) <= 0.20 * yt):
                zone_a += 1
            # Zone B: benign errors that do not lead to inappropriate treatment
            elif (yt >= 180 and yp <= 70) or (yt <= 70 and yp >= 180):
                pass  # Zone C or D
            elif (yt >= 70 and yp <= 50) or (yt <= 70 and yp >= 50 and yp <= 70):
                zone_b += 1
            else:
                zone_b += 1

        pct_a = (zone_a / n) * 100.0
        pct_b = (zone_b / n) * 100.0
        return pct_a, pct_b

    @staticmethod
    def evaluate_classification(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_prob: Optional[np.ndarray] = None,
    ) -> Dict[str, Any]:
        """Compute comprehensive binary event classification metrics."""
        y_t = np.asarray(y_true, dtype=int)
        y_p = np.asarray(y_pred, dtype=int)

        mask = (~np.isnan(y_t)) & (~np.isnan(y_p))
        yt_clean = y_t[mask]
        yp_clean = y_p[mask]

        n_samples = len(yt_clean)
        n_pos = int(np.sum(yt_clean == 1))
        n_neg = int(np.sum(yt_clean == 0))
        prevalence_pct = (n_pos / n_samples * 100.0) if n_samples > 0 else 0.0

        cm = confusion_matrix(yt_clean, yp_clean, labels=[0, 1])
        tn, fp, fn, tp = int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1])

        acc = float(accuracy_score(yt_clean, yp_clean))
        prec = float(precision_score(yt_clean, yp_clean, zero_division=0))
        rec = float(recall_score(yt_clean, yp_clean, zero_division=0))
        f1 = float(f1_score(yt_clean, yp_clean, zero_division=0))
        spec = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0

        # Probabilistic metrics
        auroc = np.nan
        auprc = np.nan
        brier = np.nan
        logloss = np.nan
        ece = np.nan

        if y_prob is not None:
            yp_prob = np.asarray(y_prob, dtype=float)[mask]
            # Handle probability columns
            if yp_prob.ndim == 2:
                prob_pos = yp_prob[:, 1]
            else:
                prob_pos = yp_prob

            prob_pos = np.clip(prob_pos, 1e-7, 1.0 - 1e-7)

            if len(np.unique(yt_clean)) > 1:
                try:
                    auroc = float(roc_auc_score(yt_clean, prob_pos))
                    p_curve, r_curve, _ = precision_recall_curve(yt_clean, prob_pos)
                    auprc = float(auc(r_curve, p_curve))
                except Exception:
                    pass

            brier = float(brier_score_loss(yt_clean, prob_pos))
            try:
                logloss = float(log_loss(yt_clean, prob_pos))
            except Exception:
                pass

            ece = float(BaselineEvaluator._calculate_ece(yt_clean, prob_pos))

        return {
            "n_samples": n_samples,
            "n_pos": n_pos,
            "n_neg": n_neg,
            "prevalence_pct": round(prevalence_pct, 2),
            "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "sensitivity": round(rec, 4),
            "specificity": round(spec, 4),
            "f1_score": round(f1, 4),
            "auroc": round(auroc, 4) if not np.isnan(auroc) else None,
            "auprc": round(auprc, 4) if not np.isnan(auprc) else None,
            "brier_score": round(brier, 4) if not np.isnan(brier) else None,
            "log_loss": round(logloss, 4) if not np.isnan(logloss) else None,
            "expected_calibration_error": round(ece, 4) if not np.isnan(ece) else None,
        }

    @staticmethod
    def _calculate_ece(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
        """Calculate Expected Calibration Error (ECE) across probability deciles."""
        bin_limits = np.linspace(0.0, 1.0, n_bins + 1)
        ece = 0.0
        n_total = len(y_true)
        if n_total == 0:
            return 0.0

        for i in range(n_bins):
            low, high = bin_limits[i], bin_limits[i + 1]
            in_bin = (y_prob >= low) & (y_prob < high if i < n_bins - 1 else y_prob <= high)
            n_in_bin = np.sum(in_bin)
            if n_in_bin > 0:
                acc_bin = np.mean(y_true[in_bin])
                conf_bin = np.mean(y_prob[in_bin])
                ece += (n_in_bin / n_total) * abs(acc_bin - conf_bin)

        return float(ece)

    @staticmethod
    def compute_patient_clustered_ci(
        df_eval: pd.DataFrame,
        patient_col: str,
        metric_fn: Any,
        n_bootstrap: int = 1000,
        alpha: float = 0.05,
        random_seed: int = 42,
    ) -> Dict[str, Tuple[float, float]]:
        """Patient-level bootstrap resampling to compute 95% empirical confidence intervals."""
        rng = np.random.RandomState(random_seed)
        unique_patients = df_eval[patient_col].unique()
        n_patients = len(unique_patients)

        bootstrap_metrics: Dict[str, List[float]] = {}

        for _ in range(n_bootstrap):
            sampled_patients = rng.choice(unique_patients, size=n_patients, replace=True)
            # Create bootstrap sample respecting patient clustering
            sample_df = pd.concat([df_eval[df_eval[patient_col] == pat] for pat in sampled_patients], ignore_index=True)
            res = metric_fn(sample_df)
            for k, v in res.items():
                if isinstance(v, (int, float)) and not np.isnan(v):
                    bootstrap_metrics.setdefault(k, []).append(float(v))

        cis = {}
        for k, vals in bootstrap_metrics.items():
            if len(vals) > 0:
                lower = float(np.percentile(vals, 100.0 * (alpha / 2.0)))
                upper = float(np.percentile(vals, 100.0 * (1.0 - alpha / 2.0)))
                cis[k] = (round(lower, 4), round(upper, 4))

        return cis
