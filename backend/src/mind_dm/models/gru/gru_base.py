"""MIND-DM: Base GRU Architecture.
Prompt 20/54: Abstract recurrent model with strict input validation, projection, and causal encoding.
"""

from typing import Any, Dict, Optional, Tuple
import torch
import torch.nn as nn

from mind_dm.models.gru.components.input_projection import InputProjection
from mind_dm.models.gru.components.sequence_encoder import GRUSequenceEncoder


class BaseGRUModel(nn.Module):
    """Base class for all MIND-DM recurrent GRU predictive models."""

    def __init__(
        self,
        input_dim: int,
        hidden_dim: int = 64,
        num_layers: int = 1,
        dropout: float = 0.0,
        projection_dim: Optional[int] = None,
        use_packed_sequence: bool = False,
    ):
        super().__init__()
        self._validate_config(input_dim, hidden_dim, num_layers, dropout)

        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.dropout_rate = dropout
        self.projection_dim = projection_dim
        self.use_packed_sequence = use_packed_sequence

        # Input projection layer (optional)
        if projection_dim is not None and projection_dim > 0:
            self.projection = InputProjection(
                in_features=input_dim,
                out_features=projection_dim,
                activation="relu",
                dropout=dropout,
                use_layer_norm=True,
            )
            encoder_input_size = projection_dim
        else:
            self.projection = None
            encoder_input_size = input_dim

        # Unidirectional GRU encoder
        self.encoder = GRUSequenceEncoder(
            input_size=encoder_input_size,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            dropout=dropout,
            use_packed_sequence=use_packed_sequence,
        )

    @staticmethod
    def _validate_config(
        input_dim: int,
        hidden_dim: int,
        num_layers: int,
        dropout: float,
    ) -> None:
        """Enforces structural contracts on model hyperparameters."""
        if input_dim <= 0:
            raise ValueError(f"input_dim must be positive, got {input_dim}")
        if hidden_dim <= 0:
            raise ValueError(f"hidden_dim must be positive, got {hidden_dim}")
        if num_layers <= 0:
            raise ValueError(f"num_layers must be >= 1, got {num_layers}")
        if not (0.0 <= dropout < 1.0):
            raise ValueError(f"dropout must be in [0.0, 1.0), got {dropout}")

    def encode(
        self,
        x: torch.Tensor,
        lengths: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Encodes temporal input sequence to terminal hidden state and full sequence.
        
        Args:
            x: Input tensor [batch_size, seq_len, input_dim]
            lengths: Valid sequence lengths [batch_size]
            
        Returns:
            Tuple of (last_hidden, full_outputs)
        """
        if x.dim() != 3:
            raise ValueError(f"Expected 3D input tensor [batch, seq, feat], got shape {x.shape}")
        if x.shape[-1] != self.input_dim:
            raise ValueError(f"Input feature dimension {x.shape[-1]} != model input_dim {self.input_dim}")

        if torch.isnan(x).any() or torch.isinf(x).any():
            raise ValueError("Input tensor contains NaN or Inf values")

        if self.projection is not None:
            x = self.projection(x)

        return self.encoder(x, lengths=lengths)

    def count_parameters(self) -> Dict[str, int]:
        """Returns counts of total, trainable, and non-trainable parameters."""
        total = sum(p.numel() for p in self.parameters())
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        return {
            "total_parameters": total,
            "trainable_parameters": trainable,
            "non_trainable_parameters": total - trainable,
        }

    def get_config(self) -> Dict[str, Any]:
        """Serializes architecture configuration to dictionary."""
        return {
            "model_type": "GRU",
            "input_dim": self.input_dim,
            "hidden_dim": self.hidden_dim,
            "num_layers": self.num_layers,
            "dropout": self.dropout_rate,
            "projection_dim": self.projection_dim,
            "use_packed_sequence": self.use_packed_sequence,
            "parameter_counts": self.count_parameters(),
        }
