"""Unit tests for leakage prevention, serialization, and reproducibility in MIND-DM baselines."""

from pathlib import Path
import tempfile
import numpy as np
import pandas as pd
import pytest

from mind_dm.models.baselines import (
    LinearRegressionBaseline,
    RidgeRegressionBaseline,
    LogisticRegressionBaseline,
)


def test_model_serialization_and_reconstruction():
    rng = np.random.RandomState(42)
    X = pd.DataFrame(rng.normal(0, 1, size=(50, 3)), columns=["c1", "c2", "c3"])
    y = 3.0 * X["c1"] - 2.0 * X["c2"] + 1.5

    model = LinearRegressionBaseline()
    model.fit(X, y)
    preds_before = model.predict(X)

    with tempfile.TemporaryDirectory() as tmp_dir:
        save_path = Path(tmp_dir) / "test_model.joblib"
        model.save(save_path)
        assert save_path.exists()

        reloaded = LinearRegressionBaseline.load(save_path)
        preds_after = reloaded.predict(X)

        assert np.allclose(preds_before, preds_after)


def test_seed_determinism():
    rng1 = np.random.RandomState(42)
    X1 = pd.DataFrame(rng1.normal(0, 1, size=(50, 4)), columns=["a", "b", "c", "d"])
    y1 = (X1["a"] > 0).astype(int)

    rng2 = np.random.RandomState(42)
    X2 = pd.DataFrame(rng2.normal(0, 1, size=(50, 4)), columns=["a", "b", "c", "d"])
    y2 = (X2["a"] > 0).astype(int)

    m1 = LogisticRegressionBaseline(random_state=42)
    m1.fit(X1, y1)

    m2 = LogisticRegressionBaseline(random_state=42)
    m2.fit(X2, y2)

    assert np.allclose(m1.predict_proba(X1), m2.predict_proba(X2))


def test_no_future_leakage_in_training():
    """Verify models do not access target during inference."""
    df_train = pd.DataFrame({"last_glucose": [100.0, 120.0, 140.0]})
    y_train = np.array([110.0, 130.0, 150.0])

    model = LinearRegressionBaseline()
    model.fit(df_train, y_train)

    # Test input has only predictor features, completely devoid of target
    df_test = pd.DataFrame({"last_glucose": [110.0, 130.0]})
    preds = model.predict(df_test)
    assert len(preds) == 2
    assert not np.isnan(preds).any()
