"""Unit tests for LSTM Error Handling, Corrupt Inputs, and Edge Cases."""

import tempfile
from pathlib import Path
import pytest
import torch

from mind_dm.models.lstm.lstm_regressor import LSTMRegressor
from mind_dm.training.checkpoint_manager import LSTMCheckpointManager
from mind_dm.data.sequence.sequence_validation import (
    SequenceValidationError,
    validate_sequence_tensor,
)


def test_invalid_feature_dim_rejection():
    model = LSTMRegressor(input_dim=4, hidden_dim=16)
    bad_x = torch.randn(2, 5, 8)  # Feat=8 != input_dim=4
    with pytest.raises(ValueError, match="Input feature dimension"):
        model(bad_x)


def test_nan_input_rejection():
    model = LSTMRegressor(input_dim=4, hidden_dim=16)
    bad_x = torch.randn(2, 5, 4)
    bad_x[0, 1, 1] = float("nan")
    with pytest.raises(ValueError, match="contains NaN"):
        model(bad_x)


def test_empty_batch_rejection():
    with pytest.raises(SequenceValidationError, match="Empty batch"):
        validate_sequence_tensor(torch.zeros(0, 10, 4))


def test_corrupt_checkpoint_rejection():
    with tempfile.TemporaryDirectory() as tmp_dir:
        manager = LSTMCheckpointManager(checkpoints_dir=Path(tmp_dir))
        corrupt_file = Path(tmp_dir) / "corrupt_ckpt.pt"
        with open(corrupt_file, "w") as f:
            f.write("not a valid torch checkpoint")

        model = LSTMRegressor(input_dim=4, hidden_dim=16)
        with pytest.raises(Exception):
            manager.load_checkpoint(model, corrupt_file)
