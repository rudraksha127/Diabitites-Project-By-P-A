"""Unit tests for Optimized Model Artifacts, Provenance, and Reloading."""

import tempfile
from pathlib import Path
import numpy as np
import pytest

from mind_dm.models.boosting.base_boosting import BaseBoostingModel
from mind_dm.models.boosting.model_factory import BoostingModelFactory


def test_optimized_regressor_serialization_and_reload():
    np.random.seed(42)
    X = np.random.randn(80, 5)
    y = 120.0 + 10.0 * X[:, 0]

    opt_params = {
        "n_estimators": 60,
        "learning_rate": 0.04,
        "max_depth": 4,
        "subsample": 0.8,
        "reg_alpha": 0.5,
    }
    model = BoostingModelFactory.create_model("xgboost", "regression", hyperparams=opt_params)
    model.fit(X, y)
    orig_preds = model.predict(X)

    with tempfile.TemporaryDirectory() as tmp_dir:
        art_path = Path(tmp_dir) / "xgboost_opt.joblib"
        model.save(art_path)
        assert art_path.exists()

        reloaded = BaseBoostingModel.load(art_path)
        new_preds = reloaded.predict(X)
        assert np.allclose(orig_preds, new_preds, atol=1e-5)
        assert reloaded.is_fitted


def test_optimized_classifier_probabilities_reload():
    np.random.seed(42)
    X = np.random.randn(80, 5)
    y = (X[:, 0] > 0).astype(int)

    opt_params = {
        "iterations": 50,
        "learning_rate": 0.05,
        "depth": 4,
    }
    model = BoostingModelFactory.create_model("catboost", "classification", hyperparams=opt_params)
    model.fit(X, y)
    orig_probs = model.predict_proba(X)

    with tempfile.TemporaryDirectory() as tmp_dir:
        art_path = Path(tmp_dir) / "catboost_opt.joblib"
        model.save(art_path)

        reloaded = BaseBoostingModel.load(art_path)
        new_probs = reloaded.predict_proba(X)
        assert np.allclose(orig_probs, new_probs, atol=1e-5)
