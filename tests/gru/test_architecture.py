"""Unit tests for GRU Architecture, Dimensions, and Configuration Contracts."""

import pytest
import torch
import torch.nn as nn

from mind_dm.models.gru.gru_regressor import GRURegressor
from mind_dm.models.gru.gru_classifier import GRUClassifier
from mind_dm.models.gru.gru_factory import GRUModelFactory
from mind_dm.models.gru.components.input_projection import InputProjection
from mind_dm.models.gru.components.sequence_encoder import GRUSequenceEncoder


def test_gru_regressor_initialization():
    model = GRURegressor(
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

    x = torch.randn(4, 10, 4)
    out = model(x)
    assert out.shape == torch.Size([4])


def test_gru_classifier_initialization():
    model = GRUClassifier(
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


def test_gru_factory():
    cfg_reg = {
        "input_dim": 4,
        "hidden_dim": 64,
        "num_layers": 1,
        "dropout": 0.1,
    }
    model_reg = GRUModelFactory.create_model("regression", cfg_reg)
    assert isinstance(model_reg, GRURegressor)

    cfg_cls = {
        "input_dim": 10,
        "hidden_dim": 32,
        "num_layers": 2,
    }
    model_cls = GRUModelFactory.create_model("classification", cfg_cls)
    assert isinstance(model_cls, GRUClassifier)


def test_invalid_configurations():
    with pytest.raises(ValueError, match="input_dim must be positive"):
        GRURegressor(input_dim=-1, hidden_dim=32)

    with pytest.raises(ValueError, match="hidden_dim must be positive"):
        GRURegressor(input_dim=4, hidden_dim=0)

    with pytest.raises(ValueError, match="num_layers must be >= 1"):
        GRURegressor(input_dim=4, hidden_dim=32, num_layers=0)

    with pytest.raises(ValueError, match="dropout must be in"):
        GRURegressor(input_dim=4, hidden_dim=32, dropout=1.5)


def test_parameter_counting():
    model = GRURegressor(input_dim=4, hidden_dim=32, num_layers=1)
    counts = model.count_parameters()
    assert counts["total_parameters"] > 0
    assert counts["trainable_parameters"] == counts["total_parameters"]
    assert counts["non_trainable_parameters"] == 0
