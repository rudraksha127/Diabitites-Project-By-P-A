"""MIND-DM: Adapter 5 — Clinical Event-Based Model Adapter.

Encodes episodic EHR records and inpatient encounters into discrete token streams
with relative temporal offsets for Med-BERT and clinical language transformers.
"""

from typing import Any, Dict, List, Optional
import numpy as np


class EventBasedModelAdapter:
    """Formats asynchronous clinical event streams into discrete token sequences."""

    @staticmethod
    def format_encounter_tokens(
        event_stream: List[Dict[str, Any]],
        vocab_map: Dict[str, int],
        max_tokens: int = 128,
        pad_token_id: int = 0,
    ) -> Dict[str, np.ndarray]:
        """Convert list of clinical event dicts into token tensors.
        
        Args:
            event_stream: List of clinical tokens (tau, type, code, val).
            vocab_map: Dictionary mapping concept code string to integer token ID.
            max_tokens: Maximum token length.
            pad_token_id: Token ID used for padding.
            
        Returns:
            Dictionary with:
                - 'input_ids': [max_tokens] integer array of concept tokens
                - 'relative_days': [max_tokens] float array of elapsed days
                - 'attention_mask': [max_tokens] integer mask (1=valid, 0=padded)
        """
        n_events = len(event_stream)
        v_len = min(n_events, max_tokens)

        input_ids = np.full(max_tokens, pad_token_id, dtype=np.int32)
        rel_days = np.zeros(max_tokens, dtype=np.float32)
        attn_mask = np.zeros(max_tokens, dtype=np.int32)

        for i in range(v_len):
            ev = event_stream[i]
            code = str(ev.get("concept_code", ev.get("code", "UNKNOWN")))
            token_id = vocab_map.get(code, 1)  # 1 = <UNK>

            input_ids[i] = token_id
            rel_days[i] = float(ev.get("relative_days", ev.get("tau_days", 0.0)))
            attn_mask[i] = 1

        return {
            "input_ids": input_ids,
            "relative_days": rel_days,
            "attention_mask": attn_mask,
        }
