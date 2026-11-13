"""MIND-DM: Regression Output Head for GRU Models.
Prompt 20/54: Predicts scalar or vector continuous values from recurrent hidden states.
"""

from typing import Optional
import torch
import torch.nn as nn


class RegressionHead(nn.Module):
    """Linear or multi-layer regression output head."""

    def __init__(
        self,
        in_features: int,
        hidden_dim: Optional[int] = None,
        out_features: int = 1,
        dropout: float = 0.0,
    ):
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features

        if hidden_dim is not None and hidden_dim > 0:
            self.head = nn.Sequential(
                nn.Linear(in_features, hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout) if dropout > 0.0 else nn.Identity(),
                nn.Linear(hidden_dim, out_features),
            )
        else:
            if dropout > 0.0:
                self.head = nn.Sequential(
                    nn.Dropout(dropout),
                    nn.Linear(in_features, out_features),
                )
            else:
                self.head = nn.Linear(in_features, out_features)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Projects terminal hidden state [batch_size, in_features] to continuous prediction.
        
        If out_features == 1, squeezes trailing dimension to return [batch_size].
        """
        out = self.head(x)
        if self.out_features == 1 and out.dim() > 1 and out.shape[-1] == 1:
            out = out.squeeze(-1)
        return out
