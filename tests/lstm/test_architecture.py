"""Unit tests for LSTM Architecture, Dimensions, and Configuration Contracts."""

import pytest
import torch
import torch.nn as nn

from mind_dm.models.lstm.lstm_regressor import LSTMRegressor
from mind_dm.models.lstm.lstm_classifier import LSTMClassifier
from mind_dm.models.lstm.lstm_factory import LSTMModelFactory
from mind_dm.models.lstm.components.input_projection import InputProjection
from mind_dm.models.lstm.components.sequence_encoder import LSTMSequenceEncoder


def test_lstm_regressor_initialization():
    model = LSTMRegressor(
        input_dim=4,
        hidden_dim=32,
        num_layers=2,
        dropout=0.1,
        out_features=1,
    )
    assert isinstance(model, nn.Module)
    assert model.input_dim == 4
    assert model.hidden_dim == 32
    assert model.num_layers == 2

    # Forward pass on dummy batch [batch=4, seq_len=10, feat=4]
    x = torch.randn(4, 10, 4)
    out = model(x)
    assert out.shape == torch.Size([4])


def test_lstm_classifier_initialization():
    model = LSTMClassifier(
        input_dim=6,
        hidden_dim=48,
        num_layers=1,
        dropout=0.2,
        out_features=1,
    )
    x = torch.randn(5, 12, 6)
    logits = model(x)
    assert logits.shape == torch.Size([5])

    probs = model.predict_proba(x)
    assert probs.shape == torch.Size([5])
    assert (probs >= 0.0).all() and (probs <= 1.0).all()


def test_input_projection_and_dropout():
    proj = InputProjection(
        in_features=8,
        out_features=16,
        activation="relu",
        dropout=0.1,
        use_layer_norm=True,
    )
    x = torch.randn(2, 5, 8)
    out = proj(x)
    assert out.shape == torch.Size([2, 5, 16])


def test_config_validation_errors():
    # Negative input dim
    with pytest.raises(ValueError, match="input_dim must be positive"):
        LSTMRegressor(input_dim=-1, hidden_dim=32)

    # Zero hidden dim
    with pytest.raises(ValueError, match="hidden_dim must be positive"):
        LSTMRegressor(input_dim=4, hidden_dim=0)

    # Invalid num layers
    with pytest.raises(ValueError, match="num_layers must be >= 1"):
        LSTMRegressor(input_dim=4, hidden_dim=32, num_layers=0)

    # Invalid dropout
    with pytest.raises(ValueError, match="dropout must be in"):
        LSTMRegressor(input_dim=4, hidden_dim=32, dropout=1.5)


def test_lstm_factory():
    reg_cfg = {"input_dim": 4, "hidden_dim": 32, "num_layers": 1}
    reg = LSTMModelFactory.create_model("regression", reg_cfg)
    assert isinstance(reg, LSTMRegressor)

    cls_cfg = {"input_dim": 5, "hidden_dim": 64, "num_layers": 2}
    cls_mod = LSTMModelFactory.create_model("classification", cls_cfg)
    assert isinstance(cls_mod, LSTMClassifier)

    with pytest.raises(ValueError, match="Unknown task_type"):
        LSTMModelFactory.create_model("unsupported_task", reg_cfg)
