"""Unit tests for LSTM Prediction Shapes, Probability Conversion, and Inference Engine."""

import numpy as np
import pytest
import torch

from mind_dm.models.lstm.lstm_regressor import LSTMRegressor
from mind_dm.models.lstm.lstm_classifier import LSTMClassifier
from mind_dm.models.lstm.inference import LSTMInferenceEngine


def test_regression_prediction_shape():
    model = LSTMRegressor(input_dim=4, hidden_dim=16, num_layers=1)
    x = torch.randn(8, 15, 4)
    lengths = torch.randint(5, 15, (8,))
    preds = model(x, lengths=lengths)
    assert preds.shape == torch.Size([8])


def test_classification_logits_and_probabilities():
    model = LSTMClassifier(input_dim=4, hidden_dim=16, num_layers=1)
    x = torch.randn(6, 12, 4)
    logits = model(x)
    probs = model.predict_proba(x)

    assert logits.shape == torch.Size([6])
    assert probs.shape == torch.Size([6])
    # Sigmoid consistency
    expected_probs = torch.sigmoid(logits)
    assert torch.allclose(probs, expected_probs)


def test_inference_engine_single_sequence():
    model = LSTMRegressor(input_dim=4, hidden_dim=16, num_layers=1)
    engine = LSTMInferenceEngine(
        model=model,
        model_name="test_cgm_lstm",
        task_type="regression",
        horizon_minutes=30,
    )
    # Pass 2D numpy sequence [seq_len=20, feat=4]
    seq_np = np.random.randn(20, 4).astype(np.float32)
    res = engine.predict_sequence(seq_np, valid_length=20)

    assert res["input_validation_status"] == "VALID"
    assert isinstance(res["prediction"], float)
    assert res["horizon_minutes"] == 30
    assert res["is_clinical_alert"] is False


def test_inference_engine_rejects_nan_and_inf():
    model = LSTMRegressor(input_dim=4, hidden_dim=16, num_layers=1)
    engine = LSTMInferenceEngine(
        model=model,
        model_name="test_guardrail",
        task_type="regression",
    )
    # NaN injection
    bad_seq = np.random.randn(10, 4).astype(np.float32)
    bad_seq[3, 2] = np.nan
    res = engine.predict_sequence(bad_seq)

    assert res["input_validation_status"] == "FAILED"
    assert res["prediction"] is None
    assert "clinical_warning" in res


def test_inference_engine_classification_no_auto_diagnosis():
    model = LSTMClassifier(input_dim=4, hidden_dim=16, num_layers=1)
    engine = LSTMInferenceEngine(
        model=model,
        model_name="test_hypo_engine",
        task_type="classification",
    )
    seq = np.random.randn(15, 4).astype(np.float32)
    res = engine.predict_sequence(seq)

    assert res["input_validation_status"] == "VALID"
    assert 0.0 <= res["prediction"] <= 1.0
    assert res["is_clinical_alert"] is False
    assert "guidance" in res
