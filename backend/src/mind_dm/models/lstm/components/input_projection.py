"""MIND-DM: LSTM Input Projection Layer.
Prompt 19/54: Optional feature projection prior to recurrent sequence encoding.
"""

from typing import Optional
import torch
import torch.nn as nn


class InputProjection(nn.Module):
    """Linearly projects input features into an embedding dimension with normalization and dropout."""

    def __init__(
        self,
        in_features: int,
        out_features: int,
        activation: str = "relu",
        dropout: float = 0.0,
        use_layer_norm: bool = False,
    ):
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features

        layers = [nn.Linear(in_features, out_features)]
        if use_layer_norm:
            layers.append(nn.LayerNorm(out_features))

        if activation == "relu":
            layers.append(nn.ReLU())
        elif activation == "gelu":
            layers.append(nn.GELU())
        elif activation == "tanh":
            layers.append(nn.Tanh())
        elif activation == "none" or activation is None:
            pass
        else:
            raise ValueError(f"Unsupported activation: {activation}")

        if dropout > 0.0:
            layers.append(nn.Dropout(dropout))

        self.projection = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass projecting [batch_size, seq_len, in_features] -> [batch_size, seq_len, out_features]."""
        return self.projection(x)
