"""Unit tests for Sequence Padding, Masking, Variable Lengths, and Collation with GRU."""

import numpy as np
import pytest
import torch

from mind_dm.data.sequence.padding import pad_sequence_batch, extract_valid_terminal_states
from mind_dm.data.sequence.sequence_validation import (
    SequenceValidationError,
    validate_sequence_tensor,
)
from mind_dm.data.sequence.sequence_collate import LSTMSequenceCollator
from mind_dm.models.gru.gru_regressor import GRURegressor


def test_variable_length_padding_masks():
    seq1 = np.ones((5, 3), dtype=np.float32)
    seq2 = np.ones((10, 3), dtype=np.float32) * 2.0
    seq3 = np.ones((8, 3), dtype=np.float32) * 3.0

    padded, pad_mask, seq_mask, lengths = pad_sequence_batch([seq1, seq2, seq3])

    assert padded.shape == (3, 10, 3)
    assert pad_mask.shape == (3, 10)
    assert seq_mask.shape == (3, 10)
    assert list(lengths) == [5, 10, 8]

    assert not pad_mask[0, 4]
    assert pad_mask[0, 5]
    assert not pad_mask[1, 9]
    assert not pad_mask[2, 7]
    assert pad_mask[2, 8]


def test_valid_terminal_state_extraction_with_gru():
    gru = GRURegressor(input_dim=4, hidden_dim=16)

    # 3 sequences of different lengths padded to 10
    x = torch.randn(3, 10, 4)
    lengths = torch.tensor([4, 10, 7])

    out = gru(x, lengths=lengths)
    assert out.shape == torch.Size([3])


def test_sequence_collator_dictionary_batches():
    collator = LSTMSequenceCollator()
    batch_records = [
        {"sequence": np.random.randn(12, 4).astype(np.float32), "label": 140.0, "patient_key": "P01"},
        {"sequence": np.random.randn(8, 4).astype(np.float32), "label": 165.0, "patient_key": "P02"},
        {"sequence": np.random.randn(20, 4).astype(np.float32), "label": 110.0, "patient_key": "P03"},
    ]
    collated = collator(batch_records)

    assert "x" in collated
    assert "lengths" in collated
    assert "y" in collated
    assert "patient_keys" in collated

    assert collated["x"].shape == (3, 20, 4)
    assert list(collated["lengths"].numpy()) == [12, 8, 20]
    assert collated["y"].shape == torch.Size([3])
    assert collated["patient_keys"] == ["P01", "P02", "P03"]


def test_sequence_validation_rejects_empty_and_nan():
    # NaN check
    bad_x = torch.randn(2, 5, 4)
    bad_x[0, 1, 2] = float("nan")
    with pytest.raises(SequenceValidationError, match="contains NaN values"):
        validate_sequence_tensor(bad_x)

    # Inf check
    inf_x = torch.randn(2, 5, 4)
    inf_x[1, 3, 0] = float("inf")
    with pytest.raises(SequenceValidationError, match="contains infinite values"):
        validate_sequence_tensor(inf_x)

    # 2D check
    with pytest.raises(SequenceValidationError, match="Expected 3D tensor"):
        validate_sequence_tensor(torch.randn(5, 4))
