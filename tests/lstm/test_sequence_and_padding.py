"""Unit tests for Sequence Padding, Masking, Variable Lengths, and Collation."""

import numpy as np
import pytest
import torch

from mind_dm.data.sequence.padding import pad_sequence_batch, extract_valid_terminal_states
from mind_dm.data.sequence.sequence_validation import (
    SequenceValidationError,
    validate_sequence_tensor,
)
from mind_dm.data.sequence.sequence_collate import LSTMSequenceCollator


def test_variable_length_padding_masks():
    seq1 = np.ones((5, 3), dtype=np.float32)
    seq2 = np.ones((10, 3), dtype=np.float32) * 2.0
    seq3 = np.ones((8, 3), dtype=np.float32) * 3.0

    padded, pad_mask, seq_mask, lengths = pad_sequence_batch([seq1, seq2, seq3])

    assert padded.shape == (3, 10, 3)
    assert pad_mask.shape == (3, 10)
    assert seq_mask.shape == (3, 10)
    assert list(lengths) == [5, 10, 8]

    # Verify pad mask is False on valid positions and True on padded positions
    assert not pad_mask[0, 4]
    assert pad_mask[0, 5]
    assert not pad_mask[1, 9]
    assert not pad_mask[2, 7]
    assert pad_mask[2, 8]

    # Verify seq mask is 1.0 on valid, 0.0 on padded
    assert seq_mask[0, 4] == 1.0
    assert seq_mask[0, 5] == 0.0


def test_valid_terminal_state_extraction_avoids_padding():
    batch_size = 3
    seq_len = 6
    hidden_dim = 4

    # Construct mock hidden state where value at (b, t) is (t + 1)
    hidden_states = torch.zeros(batch_size, seq_len, hidden_dim)
    for t in range(seq_len):
        hidden_states[:, t, :] = t + 1.0

    # Variable lengths
    lengths = torch.tensor([2, 5, 3], dtype=torch.int64)
    terminals = extract_valid_terminal_states(hidden_states, lengths)

    assert terminals.shape == (3, 4)
    # Item 0 has length 2 -> terminal is index 1 -> value 2.0
    assert torch.allclose(terminals[0], torch.tensor(2.0))
    # Item 1 has length 5 -> terminal is index 4 -> value 5.0
    assert torch.allclose(terminals[1], torch.tensor(5.0))
    # Item 2 has length 3 -> terminal is index 2 -> value 3.0
    assert torch.allclose(terminals[2], torch.tensor(3.0))


def test_sequence_collator():
    collator = LSTMSequenceCollator(pad_value=0.0)
    batch_data = [
        {"sequence": np.random.randn(4, 3).astype(np.float32), "label": 1.0, "patient_key": "P01"},
        {"sequence": np.random.randn(7, 3).astype(np.float32), "label": 0.0, "patient_key": "P02"},
    ]
    batch = collator(batch_data)

    assert "x" in batch and "lengths" in batch and "pad_mask" in batch and "y" in batch
    assert batch["x"].shape == (2, 7, 3)
    assert list(batch["lengths"].numpy()) == [4, 7]
    assert list(batch["y"].numpy()) == [1.0, 0.0]


def test_sequence_validation_guardrails():
    # Valid tensor
    valid_x = torch.randn(4, 10, 4)
    validate_sequence_tensor(valid_x, lengths=torch.tensor([10, 10, 10, 10]))

    # Rejection of NaN
    nan_x = valid_x.clone()
    nan_x[0, 0, 0] = float("nan")
    with pytest.raises(SequenceValidationError, match="contains NaN"):
        validate_sequence_tensor(nan_x)

    # Rejection of Inf
    inf_x = valid_x.clone()
    inf_x[0, 0, 0] = float("inf")
    with pytest.raises(SequenceValidationError, match="contains infinite"):
        validate_sequence_tensor(inf_x)

    # Rejection of wrong dimensions
    with pytest.raises(SequenceValidationError, match="Expected 3D tensor"):
        validate_sequence_tensor(torch.randn(10, 4))
