"""MIND-DM: Adapter 4 — Transformer & PatchTST Sequence Adapter.

Formats temporal embeddings, attention masks, and patch projections
for attention-based foundational time series architectures.
"""

from typing import Any, Dict, List, Optional
import numpy as np


class TransformerSequenceAdapter:
    """Formats inputs for Transformers, PatchTST, and Time-MoE architectures."""

    @staticmethod
    def format_batch(
        sequence_list: List[Dict[str, Any]],
        max_length: int = 96,
        value_key: str = "glucose_scaled",
        temporal_keys: List[str] = [
            "sin_time_of_day",
            "cos_time_of_day",
            "sin_day_of_week",
            "cos_day_of_week",
            "relative_time_to_index",
            "log_delta_minutes",
        ],
    ) -> Dict[str, np.ndarray]:
        """Assemble attention tensors and continuous temporal positional embeddings.
        
        Returns:
            Dictionary with:
                - 'values': [B, K, 1] Value channel
                - 'temporal_embeddings': [B, K, F] Multi-scale temporal continuous features
                - 'attention_mask': [B, K] Integer attention mask (1=attend, 0=ignore)
                - 'padding_mask': [B, K] Boolean padding mask (True=pad)
        """
        batch_size = len(sequence_list)
        n_temp = len(temporal_keys)

        val_tensor = np.zeros((batch_size, max_length, 1), dtype=np.float32)
        temp_tensor = np.zeros((batch_size, max_length, n_temp), dtype=np.float32)
        attn_mask = np.zeros((batch_size, max_length), dtype=np.int32)
        pad_mask = np.ones((batch_size, max_length), dtype=bool)

        for b_idx, seq in enumerate(sequence_list):
            seq_len = seq.get("sequence_length", len(seq.get(value_key, [])))
            v_len = min(seq_len, max_length)

            vals = np.array(seq.get(value_key, np.zeros(v_len)), dtype=np.float32)[:v_len]
            clean_vals = np.where(np.isnan(vals), 0.0, vals)
            val_tensor[b_idx, :v_len, 0] = clean_vals

            for t_idx, t_key in enumerate(temporal_keys):
                t_arr = np.array(seq.get(t_key, np.zeros(v_len)), dtype=np.float32)[:v_len]
                temp_tensor[b_idx, :v_len, t_idx] = t_arr

            attn_mask[b_idx, :v_len] = 1
            pad_mask[b_idx, :v_len] = False

        return {
            "values": val_tensor,
            "temporal_embeddings": temp_tensor,
            "attention_mask": attn_mask,
            "padding_mask": pad_mask,
        }
