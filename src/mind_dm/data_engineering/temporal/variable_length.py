"""MIND-DM: Variable-Length Sequence Management Module.

Provides robust padding, attention masks, non-destructive truncation,
and length-bucketed batching for variable-length clinical sequences.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np


class VariableLengthSequenceManager:
    """Manages padding, attention masks, truncation policies, and length bucketing."""

    @staticmethod
    def pad_1d_sequence(
        seq: np.ndarray,
        max_length: int,
        pad_value: float = 0.0,
        pad_side: str = "right",
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Pad a 1D sequence to max_length.
        
        Args:
            seq: 1D numpy array.
            max_length: Target sequence length.
            pad_value: Value used for padding.
            pad_side: 'right' (standard post-padding) or 'left'.
            
        Returns:
            Tuple of:
                - padded_seq: Padded array of length max_length.
                - padding_mask: Boolean array (True where padded, False where valid).
                - attention_mask: Integer array (1 where valid, 0 where padded).
        """
        curr_len = len(seq)
        if curr_len >= max_length:
            padded_seq = seq[:max_length].copy()
            pad_mask = np.zeros(max_length, dtype=bool)
            attn_mask = np.ones(max_length, dtype=np.int32)
            return padded_seq, pad_mask, attn_mask

        pad_count = max_length - curr_len
        pad_array = np.full(pad_count, pad_value, dtype=seq.dtype)

        if pad_side == "right":
            padded_seq = np.concatenate([seq, pad_array])
            pad_mask = np.concatenate([np.zeros(curr_len, dtype=bool), np.ones(pad_count, dtype=bool)])
            attn_mask = np.concatenate([np.ones(curr_len, dtype=np.int32), np.zeros(pad_count, dtype=np.int32)])
        else:
            padded_seq = np.concatenate([pad_array, seq])
            pad_mask = np.concatenate([np.ones(pad_count, dtype=bool), np.zeros(curr_len, dtype=bool)])
            attn_mask = np.concatenate([np.zeros(pad_count, dtype=np.int32), np.ones(curr_len, dtype=np.int32)])

        return padded_seq, pad_mask, attn_mask

    @staticmethod
    def truncate_sequence(
        seq: np.ndarray,
        max_length: int,
        mode: str = "tail",
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Truncate sequence exceeding max_length while capturing complete truncation metadata.
        
        Args:
            seq: Input numpy array.
            max_length: Maximum allowed sequence length.
            mode: 'tail' (keep most recent observations preceding t0) or 'head'.
            
        Returns:
            Tuple of (truncated_seq, truncation_metadata_dict).
        """
        orig_len = len(seq)
        if orig_len <= max_length:
            return seq.copy(), {
                "was_truncated": False,
                "original_length": orig_len,
                "truncated_length": orig_len,
                "excluded_events": 0,
            }

        dropped_count = orig_len - max_length
        if mode == "tail":
            truncated = seq[-max_length:].copy()
        else:
            truncated = seq[:max_length].copy()

        return truncated, {
            "was_truncated": True,
            "original_length": orig_len,
            "truncated_length": max_length,
            "excluded_events": dropped_count,
            "truncation_mode": mode,
        }

    @staticmethod
    def bucket_by_length(
        sequences: List[Dict[str, Any]],
        bucket_boundaries: List[int] = [16, 32, 64, 96],
        length_key: str = "sequence_length",
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Group sequences into length buckets to optimize batching and minimize padding."""
        buckets: Dict[str, List[Dict[str, Any]]] = {
            f"bucket_<={b}": [] for b in bucket_boundaries
        }
        buckets["bucket_overflow"] = []

        for seq_obj in sequences:
            seq_len = seq_obj.get(length_key, len(seq_obj.get("values", [])))
            assigned = False
            for b in bucket_boundaries:
                if seq_len <= b:
                    buckets[f"bucket_<={b}"].append(seq_obj)
                    assigned = True
                    break
            if not assigned:
                buckets["bucket_overflow"].append(seq_obj)

        return buckets
