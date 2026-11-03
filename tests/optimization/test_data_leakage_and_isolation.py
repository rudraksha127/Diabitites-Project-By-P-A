"""Unit tests for Data Leakage Prevention during Hyperparameter Optimization."""

import numpy as np
import optuna
import pytest

from mind_dm.optimization.objective_factory import BoostingObjectiveFactory
from mind_dm.experiments.optimization.track_a_regression import TrackAOptimizationRegressionRunner


def test_test_set_never_passed_to_objective():
    """Verify that objective factory requires only train and val, having no access to test data."""
    np.random.seed(42)
    X_tr = np.random.randn(50, 4)
    y_tr = 100.0 + 10.0 * X_tr[:, 0]
    X_va = np.random.randn(20, 4)
    y_va = 100.0 + 10.0 * X_va[:, 0]

    obj_fn = BoostingObjectiveFactory.create_regression_objective(
        model_family="xgboost",
        X_train=X_tr,
        y_train=y_tr,
        X_val=X_va,
        y_val=y_va,
        metric_name="mae",
    )

    study = optuna.create_study(direction="minimize")
    trial = study.ask()
    val_loss = obj_fn(trial)

    assert isinstance(val_loss, float)
    assert val_loss > 0.0
    assert "val_mae" in trial.user_attrs
    assert "train_mae" in trial.user_attrs
    # Assert no test metric exists in trial
    assert "test_mae" not in trial.user_attrs


def test_track_a_split_isolation_in_runner():
    runner = TrackAOptimizationRegressionRunner()
    for ds in ["shanghai_t1dm", "shanghai_t2dm"]:
        tr_f, tr_l = runner.load_split(ds, "train")
        va_f, va_l = runner.load_split(ds, "validation")
        te_f, te_l = runner.load_split(ds, "test")

        tr_pats = set(tr_l["patient_key"].unique())
        va_pats = set(va_l["patient_key"].unique())
        te_pats = set(te_l["patient_key"].unique())

        assert len(tr_pats & va_pats) == 0, f"Patient leakage train-val in {ds}"
        assert len(tr_pats & te_pats) == 0, f"Patient leakage train-test in {ds}"
        assert len(va_pats & te_pats) == 0, f"Patient leakage val-test in {ds}"
