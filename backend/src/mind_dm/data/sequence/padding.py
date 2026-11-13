"""MIND-DM: Sequence Padding and Masking Utilities.
Prompt 19/54: Strict differentiation between missing data, artificial batch padding, and terminal positions.
"""

from typing import List, Optional, Tuple, Union
import numpy as np
import torch


def pad_sequence_batch(
    sequences: List[np.ndarray],
    max_len: Optional[int] = None,
    pad_value: float = 0.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Pads a list of 2D numpy arrays [seq_len, num_features] into a single 3D batch array.
    
    Args:
        sequences: List of 2D numpy arrays with varying lengths.
        max_len: Optional ceiling length. If None, max length of sequences is used.
        pad_value: Constant value used for padding.
        
    Returns:
        Tuple of:
            - padded_x: [batch_size, max_len, num_features] float32 array
            - pad_mask: [batch_size, max_len] bool array (True where padded)
            - seq_mask: [batch_size, max_len] float32 array (1.0 where valid, 0.0 where padded)
            - lengths: [batch_size] int32 array of actual unpadded lengths
    """
    if len(sequences) == 0:
        raise ValueError("Cannot pad an empty list of sequences")

    batch_size = len(sequences)
    num_features = sequences[0].shape[-1]
    raw_max = max(seq.shape[0] for seq in sequences)
    target_len = max_len if max_len is not None else raw_max

    padded_x = np.full((batch_size, target_len, num_features), pad_value, dtype=np.float32)
    pad_mask = np.ones((batch_size, target_len), dtype=bool)
    seq_mask = np.zeros((batch_size, target_len), dtype=np.float32)
    lengths = np.zeros(batch_size, dtype=np.int32)

    for i, seq in enumerate(sequences):
        valid_len = min(seq.shape[0], target_len)
        lengths[i] = valid_len
        if valid_len > 0:
            padded_x[i, :valid_len, :] = seq[:valid_len, :]
            pad_mask[i, :valid_len] = False
            seq_mask[i, :valid_len] = 1.0

    return padded_x, pad_mask, seq_mask, lengths


def extract_valid_terminal_states(
    hidden_states: torch.Tensor,
    lengths: torch.Tensor,
) -> torch.Tensor:
    """Extracts hidden representations at the last valid index (length - 1) for each batch element.
    
    Args:
        hidden_states: [batch_size, seq_len, hidden_dim] tensor
        lengths: [batch_size] tensor of valid sequence lengths
        
    Returns:
        [batch_size, hidden_dim] terminal embeddings
    """
    batch_size, seq_len, _ = hidden_states.shape
    batch_idx = torch.arange(batch_size, device=hidden_states.device)
    last_idx = (lengths.to(hidden_states.device) - 1).clamp(min=0, max=seq_len - 1)
    return hidden_states[batch_idx, last_idx, :]
