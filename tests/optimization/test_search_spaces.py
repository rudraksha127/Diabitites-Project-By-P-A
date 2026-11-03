"""Unit tests for Hyperparameter Search Spaces and Constraints."""

import optuna
import pytest
from mind_dm.optimization.search_spaces import BoostingSearchSpaces


def test_xgboost_search_space():
    study = optuna.create_study(direction="minimize")
    trial = study.ask()
    params = BoostingSearchSpaces.sample_xgboost_params(trial, task_type="regression")

    assert 50 <= params["n_estimators"] <= 250
    assert 0.01 <= params["learning_rate"] <= 0.15
    assert 3 <= params["max_depth"] <= 6
    assert 0.60 <= params["subsample"] <= 1.0
    assert 0.60 <= params["colsample_bytree"] <= 1.0
    assert 1 <= params["min_child_weight"] <= 7


def test_catboost_search_space():
    study = optuna.create_study(direction="minimize")
    trial = study.ask()
    params = BoostingSearchSpaces.sample_catboost_params(trial, task_type="regression")

    assert 50 <= params["iterations"] <= 250
    assert 0.01 <= params["learning_rate"] <= 0.15
    assert 3 <= params["depth"] <= 6
    assert 1.0 <= params["l2_leaf_reg"] <= 10.0
    assert params["border_count"] in [32, 64, 128]
    assert params["verbose"] is False


def test_lightgbm_search_space_constraints():
    study = optuna.create_study(direction="minimize")
    trial = study.ask()
    params = BoostingSearchSpaces.sample_lightgbm_params(trial, task_type="regression")

    assert 50 <= params["n_estimators"] <= 250
    assert 3 <= params["max_depth"] <= 6
    # Architectural constraint: num_leaves must never exceed 2^max_depth
    assert params["num_leaves"] <= 2 ** params["max_depth"]
    assert 5 <= params["min_child_samples"] <= 30
    assert params["verbose"] == -1


def test_search_spaces_sample_params_dispatcher():
    study = optuna.create_study(direction="minimize")
    trial = study.ask()

    p_xgb = BoostingSearchSpaces.sample_params("xgboost", trial)
    assert "reg_alpha" in p_xgb

    p_cb = BoostingSearchSpaces.sample_params("catboost", trial)
    assert "l2_leaf_reg" in p_cb

    p_lgb = BoostingSearchSpaces.sample_params("lightgbm", trial)
    assert "num_leaves" in p_lgb

    with pytest.raises(ValueError, match="Unknown model family"):
        BoostingSearchSpaces.sample_params("random_forest", trial)
