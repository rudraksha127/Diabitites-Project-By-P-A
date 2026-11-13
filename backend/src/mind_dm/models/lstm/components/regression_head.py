"""MIND-DM: LSTM Regression Output Head.
Prompt 19/54: Maps terminal sequence embeddings to continuous clinical outcomes.
"""

from typing import Optional
import torch
import torch.nn as nn


class RegressionHead(nn.Module):
    """Linear or MLP output head for continuous prediction tasks."""

    def __init__(
        self,
        in_features: int,
        hidden_dim: Optional[int] = None,
        out_features: int = 1,
        dropout: float = 0.0,
    ):
        super().__init__()
        layers = []
        if hidden_dim is not None and hidden_dim > 0:
            layers.append(nn.Linear(in_features, hidden_dim))
            layers.append(nn.ReLU())
            if dropout > 0.0:
                layers.append(nn.Dropout(dropout))
            layers.append(nn.Linear(hidden_dim, out_features))
        else:
            if dropout > 0.0:
                layers.append(nn.Dropout(dropout))
            layers.append(nn.Linear(in_features, out_features))

        self.head = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass emitting continuous predictions [batch_size, out_features] or flattened [batch_size]."""
        out = self.head(x)
        if out.shape[-1] == 1:
            return out.squeeze(-1)
        return out
