"""
MIND-DM Boosting Evaluation Interface
Prompt 17/54: Standardized evaluation metrics computation for regression and
classification tasks, conforming to clinical and statistical benchmark contracts.
"""

from typing import Dict, Any, Tuple
import numpy as np
from sklearn.metrics import (
    mean_absolute_error,
    root_mean_squared_error,
    r2_score,
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    balanced_accuracy_score
)
from mind_dm.models.boosting.base_boosting import BaseBoostingModel


def compute_clarke_error_grid(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Computes Clarke Error Grid Analysis Zone percentages (Zones A, B, A+B, C, D, E).
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    n = len(y_true)
    if n == 0:
        return {"zone_a": 0.0, "zone_b": 0.0, "zone_a_plus_b": 0.0, "zone_c": 0.0, "zone_d": 0.0, "zone_e": 0.0}

    zone_a = 0
    zone_b = 0
    zone_c = 0
    zone_d = 0
    zone_e = 0

    for ref, pred in zip(y_true, y_pred):
        if ref <= 70:
            if pred <= 70:
                zone_a += 1
            elif pred <= 180:
                zone_b += 1
            else:
                zone_e += 1
        else:
            diff = abs(ref - pred)
            rel_diff = diff / ref
            if rel_diff <= 0.20:
                zone_a += 1
            elif (ref >= 180 and pred <= 70) or (ref <= 70 and pred >= 180):
                zone_e += 1
            elif (ref >= 70 and pred >= 180 and ref <= 180) or (ref >= 240 and pred >= 70 and pred <= 180):
                zone_c += 1
            elif (ref >= 70 and ref <= 180 and pred >= 240):
                zone_d += 1
            else:
                zone_b += 1

    pct_a = (zone_a / n) * 100.0
    pct_b = (zone_b / n) * 100.0
    return {
        "zone_a": round(pct_a, 2),
        "zone_b": round(pct_b, 2),
        "zone_a_plus_b": round(pct_a + pct_b, 2),
        "zone_c": round((zone_c / n) * 100.0, 2),
        "zone_d": round((zone_d / n) * 100.0, 2),
        "zone_e": round((zone_e / n) * 100.0, 2)
    }


def compute_expected_calibration_error(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    n_bins: int = 10
) -> float:
    """
    Computes Expected Calibration Error (ECE) for binary classification probabilities.
    """
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    if n == 0:
        return 0.0

    for i in range(n_bins):
        bin_mask = (y_prob > bin_boundaries[i]) & (y_prob <= bin_boundaries[i + 1])
        if i == 0:
            bin_mask = (y_prob >= bin_boundaries[i]) & (y_prob <= bin_boundaries[i + 1])
        bin_size = np.sum(bin_mask)
        if bin_size > 0:
            bin_acc = np.mean(y_true[bin_mask])
            bin_conf = np.mean(y_prob[bin_mask])
            ece += (bin_size / n) * abs(bin_acc - bin_conf)
    return round(float(ece), 4)


def evaluate_regression(
    y_true: np.ndarray,
    y_pred: np.ndarray
) -> Dict[str, Any]:
    """
    Standard regression evaluation reporting MAE, RMSE, MAPE, R2, and Clarke EGA.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(root_mean_squared_error(y_true, y_pred))
    denom = np.maximum(y_true, 10.0)
    mape = float(np.mean(np.abs(y_true - y_pred) / denom) * 100.0)
    r2 = float(r2_score(y_true, y_pred))
    clarke = compute_clarke_error_grid(y_true, y_pred)

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "mape": round(mape, 4),
        "r2": round(r2, 4),
        "clarke_ega": clarke
    }


def evaluate_classification(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.5
) -> Dict[str, Any]:
    """
    Standard binary classification evaluation reporting AUROC, AUPRC, F1, Balanced Acc,
    Sensitivity, Specificity, Brier Score, and ECE.
    """
    y_true = np.asarray(y_true, dtype=int)
    y_prob = np.asarray(y_prob, dtype=float)
    y_pred = (y_prob >= threshold).astype(int)

    n_pos = np.sum(y_true == 1)
    n_neg = np.sum(y_true == 0)

    auroc = float(roc_auc_score(y_true, y_prob)) if n_pos > 0 and n_neg > 0 else 0.5
    auprc = float(average_precision_score(y_true, y_prob)) if n_pos > 0 and n_neg > 0 else 0.0

    brier = float(brier_score_loss(y_true, y_prob))
    ece = compute_expected_calibration_error(y_true, y_prob)

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    sensitivity = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0
    f1 = float(f1_score(y_true, y_pred, zero_division=0))
    bal_acc = float(balanced_accuracy_score(y_true, y_pred))

    return {
        "auroc": round(auroc, 4),
        "auprc": round(auprc, 4),
        "sensitivity": round(sensitivity, 4),
        "specificity": round(specificity, 4),
        "f1": round(f1, 4),
        "balanced_accuracy": round(bal_acc, 4),
        "brier_score": round(brier, 4),
        "ece": round(ece, 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}
    }
