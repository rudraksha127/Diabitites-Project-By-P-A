"""Unit tests for statistical regression baselines in MIND-DM."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.models.baselines import (
    LastValuePersistence,
    MovingAverageBaseline,
    WeightedMovingAverageBaseline,
    LinearTrendExtrapolation,
    AutoregressiveBaseline,
    LinearRegressionBaseline,
    RidgeRegressionBaseline,
    LassoRegressionBaseline,
    ElasticNetBaseline,
)


def test_last_value_persistence_tabular():
    df = pd.DataFrame({"mean_glucose": [140.0, 150.0], "last_glucose": [135.0, 160.0]})
    model = LastValuePersistence(feature_col="last_glucose")
    model.fit(df)
    preds = model.predict(df)
    assert np.allclose(preds, [135.0, 160.0])


def test_last_value_persistence_array():
    arr = np.array([[100.0, 110.0, 120.0], [150.0, 160.0, 170.0]])
    model = LastValuePersistence()
    model.fit(arr)
    preds = model.predict(arr)
    assert np.allclose(preds, [120.0, 170.0])


def test_moving_average_baseline():
    df = pd.DataFrame({"mean_glucose": [130.0, 145.0], "last_glucose": [125.0, 155.0]})
    model = MovingAverageBaseline(feature_col="mean_glucose")
    model.fit(df)
    preds = model.predict(df)
    assert np.allclose(preds, [130.0, 145.0])


def test_weighted_moving_average_baseline():
    df = pd.DataFrame({"last_glucose": [100.0, 200.0], "mean_glucose": [120.0, 180.0]})
    model = WeightedMovingAverageBaseline()
    model.fit(df)
    preds = model.predict(df)
    # Expected: 0.70 * last + 0.30 * mean
    expected = [0.70 * 100.0 + 0.30 * 120.0, 0.70 * 200.0 + 0.30 * 180.0]
    assert np.allclose(preds, expected)


def test_linear_trend_extrapolation():
    # Sequence with linear trend: 100, 105, 110, 115, 120 (slope = +1.0 mg/dL/min with 5m interval)
    arr = np.array([[100.0, 105.0, 110.0, 115.0, 120.0]])
    model = LinearTrendExtrapolation(horizon_minutes=30.0, sampling_interval_minutes=5.0, trend_window_points=5)
    model.fit(arr)
    preds = model.predict(arr)
    # Slope = 1.0 mg/dL/min, so +30 min -> 120 + 30 = 150
    assert np.allclose(preds, [150.0], atol=1e-2)


def test_linear_trend_physiological_clamping():
    # Sharp plummeting slope that would go negative
    arr = np.array([[100.0, 80.0, 60.0, 40.0, 20.0]])
    model = LinearTrendExtrapolation(horizon_minutes=60.0, sampling_interval_minutes=5.0, min_clamp_mgdl=20.0)
    model.fit(arr)
    preds = model.predict(arr)
    assert preds[0] == 20.0


def test_autoregressive_baseline():
    # y_t = 0.5 * y_{t-1} + 0.5 * y_{t-2}
    rng = np.random.RandomState(42)
    X = rng.normal(120.0, 15.0, size=(100, 4))
    y = 0.6 * X[:, -1] + 0.4 * X[:, -2] + rng.normal(0, 1.0, size=100)

    model = AutoregressiveBaseline(order_p=4)
    model.fit(X, y)
    preds = model.predict(X[:5])
    assert len(preds) == 5
    assert np.all(preds >= 20.0) and np.all(preds <= 600.0)


def test_regularized_linear_models():
    rng = np.random.RandomState(42)
    X = pd.DataFrame(rng.normal(0, 1, size=(50, 5)), columns=[f"f{i}" for i in range(5)])
    y = 2.0 * X["f0"] - 1.5 * X["f1"] + rng.normal(0, 0.1, size=50)

    for ModelCls in [LinearRegressionBaseline, RidgeRegressionBaseline, LassoRegressionBaseline, ElasticNetBaseline]:
        m = ModelCls()
        m.fit(X, y)
        preds = m.predict(X)
        assert len(preds) == 50
        assert not np.isnan(preds).any()
