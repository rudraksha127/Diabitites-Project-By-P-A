"""MIND-DM: Adapter 3 — GRU-D & Missingness-Aware Model Adapter.

Produces structured 5-tuple tensors (X, M, Delta, S, Q) for continuous-time
decay recurrent architectures and neural ODE models.
"""

from typing import Any, Dict, List, Optional
import numpy as np


class MissingnessAwareAdapter:
    """Formats inputs for GRU-D, Neural ODE, and decay-augmented architectures."""

    @staticmethod
    def format_grud_batch(
        sequence_list: List[Dict[str, Any]],
        max_length: int = 96,
        value_key: str = "glucose_values",
        mask_key: str = "observation_masks",
        delta_key: str = "delta_minutes",
        var_delta_key: str = "variable_deltas",
        quality_key: str = "quality_scores",
    ) -> Dict[str, np.ndarray]:
        """Assemble batch tensors for GRU-D models: (X, M, Delta, S, Q).
        
        Returns:
            Dictionary containing:
                - 'X': [B, K, 1] Observed values (0.0 for unobserved)
                - 'M': [B, K, 1] Binary observation indicators (1=observed, 0=unobserved)
                - 'Delta': [B, K, 1] Consecutive elapsed time intervals
                - 'S': [B, K, 1] Elapsed time since previous valid observation of this variable
                - 'Q': [B, K, 1] Quality confidence scores
                - 'pad_mask': [B, K] Boolean padding mask
        """
        batch_size = len(sequence_list)

        x_batch = np.zeros((batch_size, max_length, 1), dtype=np.float32)
        m_batch = np.zeros((batch_size, max_length, 1), dtype=np.float32)
        delta_batch = np.zeros((batch_size, max_length, 1), dtype=np.float32)
        s_batch = np.zeros((batch_size, max_length, 1), dtype=np.float32)
        q_batch = np.ones((batch_size, max_length, 1), dtype=np.float32)
        pad_mask = np.ones((batch_size, max_length), dtype=bool)

        for b_idx, seq in enumerate(sequence_list):
            seq_len = seq.get("sequence_length", len(seq.get(value_key, [])))
            v_len = min(seq_len, max_length)

            vals = np.array(seq.get(value_key, np.zeros(v_len)), dtype=np.float32)[:v_len]
            masks = np.array(seq.get(mask_key, np.ones(v_len)), dtype=np.float32)[:v_len]
            deltas = np.array(seq.get(delta_key, np.zeros(v_len)), dtype=np.float32)[:v_len]
            s_deltas = np.array(seq.get(var_delta_key, deltas), dtype=np.float32)[:v_len]
            quals = np.array(seq.get(quality_key, np.ones(v_len)), dtype=np.float32)[:v_len]

            # Replace NaNs in X with 0.0 (masked by M)
            vals_clean = np.where(np.isnan(vals), 0.0, vals)

            x_batch[b_idx, :v_len, 0] = vals_clean
            m_batch[b_idx, :v_len, 0] = masks
            delta_batch[b_idx, :v_len, 0] = deltas
            s_batch[b_idx, :v_len, 0] = s_deltas
            q_batch[b_idx, :v_len, 0] = quals
            pad_mask[b_idx, :v_len] = False

        return {
            "X": x_batch,
            "M": m_batch,
            "Delta": delta_batch,
            "S": s_batch,
            "Q": q_batch,
            "pad_mask": pad_mask,
        }
