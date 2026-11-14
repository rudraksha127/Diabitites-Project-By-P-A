"""Unit tests for Final Test Evaluation Protocol and Alignment."""

import numpy as np
import pytest

from mind_dm.experiments.optimization.final_test_evaluation import FinalTestEvaluator


def test_final_test_evaluation_regressor():
    np.random.seed(42)
    X_tr = np.random.randn(60, 4)
    y_tr = 110.0 + 5.0 * X_tr[:, 0]
    X_va = np.random.randn(20, 4)
    y_va = 110.0 + 5.0 * X_va[:, 0]
    X_te = np.random.randn(20, 4)
    y_te = 110.0 + 5.0 * X_te[:, 0]

    frozen_params = {"n_estimators": 25, "learning_rate": 0.05, "max_depth": 3}
    metrics = FinalTestEvaluator.evaluate_frozen_regressor(
        model_family="lightgbm",
        frozen_params=frozen_params,
        X_train=X_tr,
        y_train=y_tr,
        X_val=X_va,
        y_val=y_va,
        X_test=X_te,
        y_test=y_te,
    )
    assert "mae" in metrics
    assert "rmse" in metrics
    assert "clarke_ega_zone_a_pct" in metrics
    assert metrics["mae"] > 0.0


def test_final_test_evaluation_classifier():
    np.random.seed(42)
    X_tr = np.random.randn(60, 4)
    y_tr = (X_tr[:, 0] > 0).astype(int)
    X_va = np.random.randn(20, 4)
    y_va = (X_va[:, 0] > 0).astype(int)
    X_te = np.random.randn(20, 4)
    y_te = (X_te[:, 0] > 0).astype(int)

    frozen_params = {"n_estimators": 25, "learning_rate": 0.05, "max_depth": 3}
    metrics = FinalTestEvaluator.evaluate_frozen_classifier(
        model_family="xgboost",
        frozen_params=frozen_params,
        X_train=X_tr,
        y_train=y_tr,
        X_val=X_va,
        y_val=y_va,
        X_test=X_te,
        y_test=y_te,
    )
    assert "auroc" in metrics
    assert "auprc" in metrics
    assert "brier_score" in metrics
