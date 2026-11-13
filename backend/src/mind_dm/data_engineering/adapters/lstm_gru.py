"""MIND-DM: Adapter 2 — LSTM / GRU Sequence Adapter.

Formats temporal sequences with padding masks, explicit sequence masks,
and length-bucketed batch grouping for recurrent neural architectures.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np

from mind_dm.data_engineering.temporal.variable_length import VariableLengthSequenceManager


class LSTMMUSequenceAdapter:
    """Standardizes sequential inputs for LSTM and GRU recurrent layers."""

    @staticmethod
    def format_batch(
        sequence_list: List[Dict[str, Any]],
        max_length: int = 96,
        feature_keys: List[str] = ["glucose_scaled", "delta_minutes", "sin_time_of_day", "cos_time_of_day"],
        pad_value: float = 0.0,
    ) -> Dict[str, np.ndarray]:
        """Convert a list of sequence dictionaries into padded 3D batch tensors.
        
        Args:
            sequence_list: List of sequence dicts.
            max_length: Target sequence length.
            feature_keys: Names of feature arrays to concatenate along channel axis.
            pad_value: Value used to pad shorter sequences.
            
        Returns:
            Dictionary with:
                - 'X': 3D tensor of shape [batch_size, max_length, num_features]
                - 'pad_mask': 2D boolean tensor [batch_size, max_length] (True where padded)
                - 'seq_mask': 2D float tensor [batch_size, max_length] (1.0 where valid, 0.0 where padded)
                - 'lengths': 1D integer tensor [batch_size] of actual sequence lengths
        """
        batch_size = len(sequence_list)
        num_features = len(feature_keys)

        x_tensor = np.full((batch_size, max_length, num_features), pad_value, dtype=np.float32)
        pad_mask = np.ones((batch_size, max_length), dtype=bool)
        seq_mask = np.zeros((batch_size, max_length), dtype=np.float32)
        lengths = np.zeros(batch_size, dtype=np.int32)

        for b_idx, seq_dict in enumerate(sequence_list):
            seq_len = seq_dict.get("sequence_length", len(seq_dict.get("values", [])))
            valid_len = min(seq_len, max_length)
            lengths[b_idx] = valid_len

            # Fill feature channels
            for f_idx, f_key in enumerate(feature_keys):
                raw_f = seq_dict.get(f_key, [])
                if len(raw_f) > 0:
                    arr = np.array(raw_f, dtype=np.float32)[:valid_len]
                    x_tensor[b_idx, :valid_len, f_idx] = arr

            pad_mask[b_idx, :valid_len] = False
            seq_mask[b_idx, :valid_len] = 1.0

        return {
            "X": x_tensor,
            "pad_mask": pad_mask,
            "seq_mask": seq_mask,
            "lengths": lengths,
        }

    @staticmethod
    def bucket_sequences(
        sequence_list: List[Dict[str, Any]],
        bucket_boundaries: List[int] = [16, 32, 64, 96],
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Group sequences by length to eliminate padding overhead."""
        return VariableLengthSequenceManager.bucket_by_length(
            sequence_list, bucket_boundaries=bucket_boundaries
        )


# Alias for naming consistency
LSTMGRUSequenceAdapter = LSTMMUSequenceAdapter

