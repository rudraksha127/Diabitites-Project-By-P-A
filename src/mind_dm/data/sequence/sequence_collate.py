"""MIND-DM: Sequence Collate Function for PyTorch DataLoaders.
Prompt 19/54: Dynamically pads variable-length sequences and bundles padding/sequence masks.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import torch

from mind_dm.data.sequence.padding import pad_sequence_batch


class LSTMSequenceCollator:
    """Collates variable-length sequence dictionaries into padded PyTorch batch tensors."""

    def __init__(
        self,
        pad_value: float = 0.0,
        fixed_max_len: Optional[int] = None,
    ):
        self.pad_value = pad_value
        self.fixed_max_len = fixed_max_len

    def __call__(self, batch: List[Dict[str, Any]]) -> Dict[str, torch.Tensor]:
        """Collate callable for PyTorch DataLoader.
        
        Args:
            batch: List of item dictionaries with keys:
                - 'sequence': 2D numpy array [seq_len, num_features]
                - 'label': scalar float or int
                - 'patient_key': optional patient identifier string
                - 'lengths': optional integer length
        
        Returns:
            Dictionary containing:
                - 'x': FloatTensor [batch_size, max_seq_len, num_features]
                - 'lengths': IntTensor [batch_size]
                - 'pad_mask': BoolTensor [batch_size, max_seq_len]
                - 'seq_mask': FloatTensor [batch_size, max_seq_len]
                - 'y': FloatTensor [batch_size]
        """
        if len(batch) == 0:
            raise ValueError("Collate received empty batch")

        raw_sequences = [item["sequence"] for item in batch]
        padded_x, pad_mask, seq_mask, lengths = pad_sequence_batch(
            raw_sequences,
            max_len=self.fixed_max_len,
            pad_value=self.pad_value,
        )

        labels = [item["label"] for item in batch]
        y_tensor = torch.tensor(labels, dtype=torch.float32)

        return {
            "x": torch.from_numpy(padded_x).to(torch.float32),
            "lengths": torch.from_numpy(lengths).to(torch.int64),
            "pad_mask": torch.from_numpy(pad_mask).to(torch.bool),
            "seq_mask": torch.from_numpy(seq_mask).to(torch.float32),
            "y": y_tensor,
            "patient_keys": [item.get("patient_key", "UNKNOWN") for item in batch],
        }
