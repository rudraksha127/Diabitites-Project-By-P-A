"""Unit tests for Boosting Model Training, Prediction, Probabilities, and Clamping."""

import numpy as np
import pandas as pd
import pytest
from mind_dm.models.boosting import (
    XGBoostRegressorWrapper,
    XGBoostClassifierWrapper,
    CatBoostRegressorWrapper,
    CatBoostClassifierWrapper,
    LightGBMRegressorWrapper,
    LightGBMClassifierWrapper,
)


@pytest.fixture
def synthetic_regression_data():
    np.random.seed(42)
    X = np.random.randn(100, 5)
    y = 120.0 + 15.0 * X[:, 0] - 10.0 * X[:, 1] + np.random.randn(100) * 5.0
    return X, y


@pytest.fixture
def synthetic_classification_data():
    np.random.seed(42)
    X = np.random.randn(120, 5)
    # Imbalanced targets ~ 15% positive
    logits = -1.5 + 1.2 * X[:, 0] - 0.8 * X[:, 1]
    probs = 1.0 / (1.0 + np.exp(-logits))
    y = (probs >= 0.5).astype(int)
    return X, y


@pytest.mark.parametrize("model_cls", [
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
])
def test_regressor_fit_and_predict(model_cls, synthetic_regression_data):
    X, y = synthetic_regression_data
    model = model_cls(hyperparameters={"n_estimators": 20, "iterations": 20, "random_state": 42, "random_seed": 42, "verbose": False})
    model.fit(X[:80], y[:80])
    assert model.is_fitted

    preds = model.predict(X[80:])
    assert len(preds) == 20
    assert np.all(preds >= 20.0)
    assert np.all(preds <= 600.0)
    assert not np.any(np.isnan(preds))


@pytest.mark.parametrize("model_cls", [
    XGBoostClassifierWrapper,
    CatBoostClassifierWrapper,
    LightGBMClassifierWrapper,
])
def test_classifier_fit_predict_and_proba(model_cls, synthetic_classification_data):
    X, y = synthetic_classification_data
    model = model_cls(hyperparameters={"n_estimators": 25, "iterations": 25, "random_state": 42, "random_seed": 42, "verbose": False})
    model.fit(X[:90], y[:90])
    assert model.is_fitted

    preds = model.predict(X[90:])
    probs = model.predict_proba(X[90:])

    assert len(preds) == 30
    assert set(np.unique(preds)).issubset({0, 1})
    assert probs.shape == (30, 2)
    assert np.all(probs >= 0.0)
    assert np.all(probs <= 1.0)
    assert np.allclose(probs.sum(axis=1), 1.0, atol=1e-5)


def test_missing_value_handling_in_features():
    np.random.seed(42)
    X = np.random.randn(80, 4)
    # Inject 10% missing values
    mask = np.random.rand(*X.shape) < 0.1
    X[mask] = np.nan
    y = np.random.choice([0, 1], size=80, p=[0.85, 0.15])

    # XGBoost and LightGBM handle NaNs natively
    xgb = XGBoostClassifierWrapper(n_estimators=10)
    xgb.fit(X[:60], y[:60])
    p_xgb = xgb.predict_proba(X[60:])
    assert p_xgb.shape == (20, 2)

    lgb = LightGBMClassifierWrapper(n_estimators=10)
    lgb.fit(X[:60], y[:60])
    p_lgb = lgb.predict_proba(X[60:])
    assert p_lgb.shape == (20, 2)
