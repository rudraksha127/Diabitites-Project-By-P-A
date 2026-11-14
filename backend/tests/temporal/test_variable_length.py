"""Unit tests for VariableLengthSequenceManager."""

import numpy as np
import pytest

from mind_dm.data_engineering.temporal.variable_length import VariableLengthSequenceManager


def test_pad_1d_sequence_right():
    seq = np.array([1.0, 2.0, 3.0])
    padded, pad_mask, attn_mask = VariableLengthSequenceManager.pad_1d_sequence(
        seq, max_length=5, pad_value=0.0, pad_side="right"
    )
    assert len(padded) == 5
    assert np.allclose(padded, [1.0, 2.0, 3.0, 0.0, 0.0])
    assert list(pad_mask) == [False, False, False, True, True]
    assert list(attn_mask) == [1, 1, 1, 0, 0]


def test_pad_1d_sequence_left():
    seq = np.array([10.0, 20.0])
    padded, pad_mask, attn_mask = VariableLengthSequenceManager.pad_1d_sequence(
        seq, max_length=4, pad_value=-1.0, pad_side="left"
    )
    assert len(padded) == 4
    assert np.allclose(padded, [-1.0, -1.0, 10.0, 20.0])
    assert list(pad_mask) == [True, True, False, False]
    assert list(attn_mask) == [0, 0, 1, 1]


def test_truncate_sequence_tail():
    seq = np.array([1, 2, 3, 4, 5])
    trunc, meta = VariableLengthSequenceManager.truncate_sequence(seq, max_length=3, mode="tail")
    assert np.allclose(trunc, [3, 4, 5])
    assert meta["was_truncated"] is True
    assert meta["original_length"] == 5
    assert meta["truncated_length"] == 3
    assert meta["excluded_events"] == 2


def test_truncate_sequence_no_op():
    seq = np.array([1, 2])
    trunc, meta = VariableLengthSequenceManager.truncate_sequence(seq, max_length=4)
    assert np.allclose(trunc, [1, 2])
    assert meta["was_truncated"] is False


def test_bucket_by_length():
    seqs = [
        {"sequence_length": 10},
        {"sequence_length": 20},
        {"sequence_length": 35},
        {"sequence_length": 100},
    ]
    buckets = VariableLengthSequenceManager.bucket_by_length(
        seqs, bucket_boundaries=[16, 32, 64, 96]
    )
    assert len(buckets["bucket_<=16"]) == 1
    assert len(buckets["bucket_<=32"]) == 1
    assert len(buckets["bucket_<=64"]) == 1
    assert len(buckets["bucket_overflow"]) == 1
