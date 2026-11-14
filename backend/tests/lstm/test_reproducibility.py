"""Unit tests for Reproducibility, Seed Determinism, and Configuration Freezing."""

import pytest
import torch
import torch.nn as nn

from mind_dm.models.lstm.lstm_regressor import LSTMRegressor


def test_seed_determinism():
    torch.manual_seed(42)
    m1 = LSTMRegressor(input_dim=4, hidden_dim=32, num_layers=1)
    w1 = m1.encoder.lstm.weight_ih_l0.clone()

    torch.manual_seed(42)
    m2 = LSTMRegressor(input_dim=4, hidden_dim=32, num_layers=1)
    w2 = m2.encoder.lstm.weight_ih_l0.clone()

    # Exact deterministic weight initialization under fixed seed
    assert torch.allclose(w1, w2)


def test_forward_pass_determinism():
    torch.manual_seed(123)
    model = LSTMRegressor(input_dim=4, hidden_dim=32, num_layers=1, dropout=0.0)
    model.eval()

    x = torch.randn(4, 10, 4)
    with torch.no_grad():
        out1 = model(x)
        out2 = model(x)

    assert torch.allclose(out1, out2)


def test_config_immutability():
    model = LSTMRegressor(input_dim=4, hidden_dim=64, num_layers=2, dropout=0.2)
    cfg = model.get_config()

    assert cfg["input_dim"] == 4
    assert cfg["hidden_dim"] == 64
    assert cfg["num_layers"] == 2
    assert cfg["dropout"] == 0.2
    assert cfg["task_type"] == "regression"
