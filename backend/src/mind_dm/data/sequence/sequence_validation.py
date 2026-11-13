"""MIND-DM: Sequence Input Validation & Sanity Guardrails.
Prompt 19/54: Validates tensor integrity, dimension consistency, and temporal sanity.
"""

from typing import Optional
import torch


class SequenceValidationError(ValueError):
    """Raised when sequence inputs violate structural or numerical contracts."""
    pass


def validate_sequence_tensor(
    x: torch.Tensor,
    lengths: Optional[torch.Tensor] = None,
    min_len: int = 1,
    max_len: int = 1000,
    expected_dim: Optional[int] = None,
) -> None:
    """Validates structural and numerical validity of sequential batch inputs.
    
    Args:
        x: Input tensor [batch_size, seq_len, num_features]
        lengths: Optional tensor of valid lengths [batch_size]
        min_len: Minimum acceptable sequence length
        max_len: Maximum acceptable sequence length
        expected_dim: Expected feature dimension
    """
    if not isinstance(x, torch.Tensor):
        raise SequenceValidationError(f"Expected torch.Tensor, got {type(x)}")

    if x.dim() != 3:
        raise SequenceValidationError(f"Expected 3D tensor [batch, seq, feat], got shape {x.shape}")

    batch_size, seq_len, num_features = x.shape

    if batch_size == 0:
        raise SequenceValidationError("Empty batch: batch size is 0")

    if seq_len < min_len:
        raise SequenceValidationError(f"Sequence length {seq_len} is less than min_len {min_len}")

    if seq_len > max_len:
        raise SequenceValidationError(f"Sequence length {seq_len} exceeds max_len {max_len}")

    if expected_dim is not None and num_features != expected_dim:
        raise SequenceValidationError(
            f"Feature dimension {num_features} does not match expected {expected_dim}"
        )

    if torch.isnan(x).any():
        raise SequenceValidationError("Sequence input contains NaN values")

    if torch.isinf(x).any():
        raise SequenceValidationError("Sequence input contains infinite values")

    if lengths is not None:
        if lengths.dim() != 1 or lengths.shape[0] != batch_size:
            raise SequenceValidationError(
                f"lengths must be 1D tensor of size {batch_size}, got {lengths.shape}"
            )
        if (lengths < min_len).any():
            raise SequenceValidationError(f"Found sequence length < min_len {min_len}")
        if (lengths > seq_len).any():
            raise SequenceValidationError(
                f"Found sequence length exceeding tensor sequence length {seq_len}"
            )
