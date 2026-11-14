"""Unit tests for split-aware scalers and categorical encoders."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.normalization.scaling import SplitAwareScaler
from mind_dm.data_engineering.normalization.encoders import SplitAwareCategoricalEncoder
from mind_dm.data_engineering.normalization.fitted_transformers import (
    TrackAFittedTransformers,
    TrackBFittedTransformers,
)


class TestSplitAwareScaler:
    def test_standard_scaler(self):
        train = np.array([10.0, 20.0, 30.0, 40.0, 50.0])
        val = np.array([15.0, 35.0])
        test = np.array([5.0, 55.0])

        scaler = SplitAwareScaler(method="STANDARD")
        assert not scaler.is_fitted

        with pytest.raises(RuntimeError):
            scaler.transform(train)

        scaler.fit(train)
        assert scaler.is_fitted
        assert np.isclose(scaler.params["mean"], 30.0)

        norm_train = scaler.transform(train)
        assert np.isclose(np.mean(norm_train), 0.0, atol=1e-6)
        assert np.isclose(np.std(norm_train), 1.0, atol=1e-6)

        # Inversion check
        reconstructed_train = scaler.inverse_transform(norm_train)
        assert np.allclose(train, reconstructed_train)

        # Val transform uses train params
        norm_val = scaler.transform(val)
        assert len(norm_val) == 2

    def test_robust_scaler(self):
        train = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 1000.0])  # heavy outlier
        scaler = SplitAwareScaler(method="ROBUST")
        scaler.fit(train)
        norm_train = scaler.transform(train)
        assert len(norm_train) == len(train)
        assert "median" in scaler.params
        assert "iqr" in scaler.params

    def test_minmax_scaler(self):
        train = np.array([10.0, 20.0, 30.0, 40.0, 50.0])
        scaler = SplitAwareScaler(method="MINMAX")
        scaler.fit(train)
        norm_train = scaler.transform(train)
        assert np.isclose(np.min(norm_train), 0.0)
        assert np.isclose(np.max(norm_train), 1.0)

    def test_serialization(self):
        train = np.array([10.0, 20.0, 30.0])
        scaler = SplitAwareScaler(method="STANDARD")
        scaler.fit(train)
        data = scaler.to_dict()
        restored = SplitAwareScaler.from_dict(data)
        assert restored.is_fitted
        assert np.isclose(restored.params["mean"], 20.0)


class TestSplitAwareCategoricalEncoder:
    def test_onehot_encoder_with_unknown(self):
        train_cats = pd.Series(["A", "B", "A", "C"])
        val_cats = pd.Series(["A", "D", "B"])  # "D" is unseen

        encoder = SplitAwareCategoricalEncoder(mode="ONE_HOT", unknown_token="<UNKNOWN>")
        encoder.fit(train_cats)

        assert encoder.is_fitted
        assert "<UNKNOWN>" in encoder.category_to_idx
        assert "A" in encoder.category_to_idx
        assert "B" in encoder.category_to_idx
        assert "C" in encoder.category_to_idx

        # 3 classes + 1 unknown token = 4 columns
        train_mat = encoder.transform(train_cats)
        assert train_mat.shape == (4, 4)

        # In val_cats, "D" maps to index 0 (<UNKNOWN>)
        val_mat = encoder.transform(val_cats)
        assert val_mat.shape == (3, 4)
        assert val_mat[1, 0] == 1.0  # "D" is unknown

    def test_ordinal_encoder_with_unknown(self):
        train_cats = pd.Series(["low", "medium", "high"])
        val_cats = pd.Series(["low", "critical"])  # "critical" is unseen

        encoder = SplitAwareCategoricalEncoder(mode="ORDINAL", unknown_token="<UNKNOWN>")
        encoder.fit(train_cats)

        val_arr = encoder.transform(val_cats)
        assert len(val_arr) == 2
        assert val_arr[1] == 0  # unknown token index is 0


class TestFittedTransformers:
    def test_track_a_fitted_transformers(self):
        train_df = pd.DataFrame({
            "glucose_canonical_value": [100.0, 120.0, 140.0, 160.0, 180.0],
            "delta_minutes": [5.0, 10.0, 15.0, 5.0, 10.0],
        })

        pipeline = TrackAFittedTransformers(glucose_method="STANDARD")
        pipeline.fit_train_data(train_df)
        assert pipeline.is_fitted
        assert np.isclose(pipeline.glucose_scaler.params["mean"], 140.0)
        assert pipeline.log_delta_scaler.is_fitted

        d = pipeline.to_dict()
        assert d["is_fitted"] is True

    def test_track_b_fitted_transformers(self):
        train_df = pd.DataFrame({
            "length_of_stay_days": [2.0, 5.0, 8.0, 12.0],
            "num_lab_procedures": [10.0, 40.0, 60.0, 80.0],
            "race": ["Caucasian", "AfricanAmerican", "Caucasian", "Other"],
            "gender": ["Male", "Female", "Female", "Male"],
        })

        pipeline = TrackBFittedTransformers()
        pipeline.fit_train_data(
            train_df,
            numeric_cols=["length_of_stay_days", "num_lab_procedures"],
            categorical_cols=["race", "gender"],
        )
        assert pipeline.is_fitted
        assert "length_of_stay_days" in pipeline.numeric_scalers
        assert "race" in pipeline.categorical_encoders
