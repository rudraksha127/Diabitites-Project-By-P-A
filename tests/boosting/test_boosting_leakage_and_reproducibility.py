"""Unit tests for Patient Split Leakage Prevention, Seed Determinism, and Model Artifact Reloading."""

from pathlib import Path
import tempfile
import numpy as np
import pandas as pd
import pytest
from mind_dm.models.boosting import (
    BaseBoostingModel,
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
)


def test_track_a_patient_split_isolation():
    """Verify that train, validation, and test sets have zero patient overlap (P08 contract)."""
    for ds in ["shanghai_t1dm", "shanghai_t2dm"]:
        tr_lab = pd.read_parquet(f"data/model_ready/labels/{ds}/train/prediction_labels.parquet")
        va_lab = pd.read_parquet(f"data/model_ready/labels/{ds}/validation/prediction_labels.parquet")
        te_lab = pd.read_parquet(f"data/model_ready/labels/{ds}/test/prediction_labels.parquet")

        tr_pats = set(tr_lab["patient_key"].unique())
        va_pats = set(va_lab["patient_key"].unique())
        te_pats = set(te_lab["patient_key"].unique())

        assert len(tr_pats & va_pats) == 0, f"Patient leakage between train and val in {ds}"
        assert len(tr_pats & te_pats) == 0, f"Patient leakage between train and test in {ds}"
        assert len(va_pats & te_pats) == 0, f"Patient leakage between val and test in {ds}"


def test_track_b_patient_split_isolation():
    """Verify patient isolation in UCI 130 dataset."""
    tr_lab = pd.read_parquet("data/model_ready/labels/uci_130/train/prediction_labels.parquet")
    va_lab = pd.read_parquet("data/model_ready/labels/uci_130/validation/prediction_labels.parquet")
    te_lab = pd.read_parquet("data/model_ready/labels/uci_130/test/prediction_labels.parquet")

    tr_pats = set(tr_lab["patient_key"].unique())
    va_pats = set(va_lab["patient_key"].unique())
    te_pats = set(te_lab["patient_key"].unique())

    assert len(tr_pats & va_pats) == 0, "Patient leakage in UCI 130 train-val"
    assert len(tr_pats & te_pats) == 0, "Patient leakage in UCI 130 train-test"
    assert len(va_pats & te_pats) == 0, "Patient leakage in UCI 130 val-test"


@pytest.mark.parametrize("model_cls", [
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
])
def test_seed_determinism(model_cls):
    """Ensure identical predictions when fitted with the same random seed."""
    np.random.seed(42)
    X = np.random.randn(80, 4)
    y = 100.0 + 10.0 * X[:, 0] + np.random.randn(80)

    m1 = model_cls(hyperparameters={"n_estimators": 15, "iterations": 15, "random_state": 42, "random_seed": 42, "verbose": False})
    m1.fit(X, y)
    p1 = m1.predict(X)

    m2 = model_cls(hyperparameters={"n_estimators": 15, "iterations": 15, "random_state": 42, "random_seed": 42, "verbose": False})
    m2.fit(X, y)
    p2 = m2.predict(X)

    assert np.allclose(p1, p2, atol=1e-4)


@pytest.mark.parametrize("model_cls", [
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
])
def test_model_serialization_and_reload(model_cls):
    """Ensure saved model artifact reloads and matches predictions exactly."""
    np.random.seed(42)
    X = np.random.randn(60, 3)
    y = 110.0 + 8.0 * X[:, 0] + np.random.randn(60)

    model = model_cls(hyperparameters={"n_estimators": 15, "iterations": 15, "random_state": 42, "random_seed": 42, "verbose": False})
    model.fit(X, y)
    orig_preds = model.predict(X)

    with tempfile.TemporaryDirectory() as tmp_dir:
        art_path = Path(tmp_dir) / "test_model.joblib"
        model.save(art_path)
        assert art_path.exists()

        loaded_model = BaseBoostingModel.load(art_path)
        loaded_preds = loaded_model.predict(X)

        assert np.allclose(orig_preds, loaded_preds, atol=1e-5)
        assert loaded_model.is_fitted
        assert loaded_model.feature_names_ == model.feature_names_
