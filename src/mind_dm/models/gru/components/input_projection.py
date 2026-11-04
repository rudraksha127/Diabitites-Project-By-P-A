"""MIND-DM: Input Projection Layer for GRU Models.
Prompt 20/54: Feature projection, normalization, and nonlinear mapping prior to recurrent encoding.
"""

from typing import Optional
import torch
import torch.nn as nn


class InputProjection(nn.Module):
    """Linear or nonlinear projection module to adapt input feature dimension to GRU hidden dimension."""

    def __init__(
        self,
        in_features: int,
        out_features: int,
        activation: str = "relu",
        dropout: float = 0.0,
        use_layer_norm: bool = True,
    ):
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features

        layers = [nn.Linear(in_features, out_features)]

        if use_layer_norm:
            layers.append(nn.LayerNorm(out_features))

        if activation.lower() == "relu":
            layers.append(nn.ReLU())
        elif activation.lower() == "gelu":
            layers.append(nn.GELU())
        elif activation.lower() == "tanh":
            layers.append(nn.Tanh())
        elif activation.lower() == "linear" or activation.lower() == "none":
            pass
        else:
            raise ValueError(f"Unsupported activation function: {activation}")

        if dropout > 0.0:
            layers.append(nn.Dropout(dropout))

        self.projection = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Applies projection to 3D tensor [batch_size, seq_len, in_features]."""
        return self.projection(x)
