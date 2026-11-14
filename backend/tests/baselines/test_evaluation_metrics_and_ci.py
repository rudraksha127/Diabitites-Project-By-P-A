"""Unit tests for BaselineEvaluator metrics, Clarke EGA, and patient-clustered bootstrap."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


def test_evaluate_regression_metrics():
    y_true = np.array([100.0, 150.0, 200.0, 250.0])
    y_pred = np.array([105.0, 140.0, 210.0, 240.0])

    m = BaselineEvaluator.evaluate_regression(y_true, y_pred)
    assert m["n_samples"] == 4
    assert m["mae"] == 8.75
    assert m["rmse"] == 9.0139
    assert m["clarke_ega_zone_a_pct"] == 100.0


def test_evaluate_classification_metrics():
    y_true = np.array([1, 0, 1, 0, 1, 0, 0, 0])
    y_pred = np.array([1, 0, 1, 0, 0, 0, 0, 0])
    y_prob = np.array([0.9, 0.1, 0.8, 0.2, 0.4, 0.1, 0.1, 0.2])

    m = BaselineEvaluator.evaluate_classification(y_true, y_pred, y_prob=y_prob)
    assert m["n_samples"] == 8
    assert m["n_pos"] == 3
    assert m["n_neg"] == 5
    assert m["confusion_matrix"]["tp"] == 2
    assert m["confusion_matrix"]["fn"] == 1
    assert m["auroc"] is not None and m["auroc"] > 0.5
    assert m["auprc"] is not None
    assert m["expected_calibration_error"] is not None


def test_patient_clustered_bootstrap_ci():
    df = pd.DataFrame({
        "patient_key": ["p1", "p1", "p2", "p2", "p3", "p3", "p4", "p4"],
        "y_true": [120.0, 125.0, 150.0, 155.0, 180.0, 185.0, 210.0, 215.0],
        "y_pred": [122.0, 124.0, 148.0, 157.0, 178.0, 188.0, 208.0, 218.0],
    })

    def metric_fn(sub_df: pd.DataFrame) -> dict:
        return BaselineEvaluator.evaluate_regression(sub_df["y_true"].values, sub_df["y_pred"].values)

    cis = BaselineEvaluator.compute_patient_clustered_ci(
        df, patient_col="patient_key", metric_fn=metric_fn, n_bootstrap=100
    )
    assert "mae" in cis
    lower, upper = cis["mae"]
    assert lower <= upper
    assert lower >= 0.0
