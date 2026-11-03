"""MIND-DM: PyTorch Training and Evaluation Metrics.
Prompt 19/54: Metric calculation for clinical regression and classification models.
"""

from typing import Any, Dict
import numpy as np
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    roc_auc_score,
    average_precision_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    brier_score_loss,
    log_loss,
    confusion_matrix,
)


def compute_regression_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
) -> Dict[str, float]:
    """Computes standard clinical regression metrics."""
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    try:
        r2 = float(r2_score(y_true, y_pred))
    except Exception:
        r2 = 0.0

    return {
        "mae": mae,
        "rmse": rmse,
        "mse": mse,
        "r2": r2,
    }


def compute_classification_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.5,
) -> Dict[str, float]:
    """Computes comprehensive binary classification metrics."""
    y_prob_clipped = np.clip(y_prob, 1e-7, 1.0 - 1e-7)
    y_pred_binary = (y_prob >= threshold).astype(int)

    # Base metrics
    acc = float(accuracy_score(y_true, y_pred_binary))
    prec = float(precision_score(y_true, y_pred_binary, zero_division=0))
    rec = float(recall_score(y_true, y_pred_binary, zero_division=0))
    f1 = float(f1_score(y_true, y_pred_binary, zero_division=0))

    try:
        auroc = float(roc_auc_score(y_true, y_prob))
    except Exception:
        auroc = 0.5

    try:
        auprc = float(average_precision_score(y_true, y_prob))
    except Exception:
        auprc = float(np.mean(y_true))

    try:
        brier = float(brier_score_loss(y_true, y_prob))
    except Exception:
        brier = float(np.mean((y_true - y_prob) ** 2))

    try:
        ll = float(log_loss(y_true, y_prob_clipped))
    except Exception:
        ll = 0.0

    # Sensitivity & Specificity
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred_binary, labels=[0, 1]).ravel()
    sensitivity = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0

    return {
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1_score": f1,
        "sensitivity": sensitivity,
        "specificity": specificity,
        "auroc": auroc,
        "auprc": auprc,
        "brier_score": brier,
        "log_loss": ll,
    }
