"""MIND-DM: Classification Output Head for GRU Models.
Prompt 20/54: Predicts event log-odds (logits) from recurrent hidden states.
"""

from typing import Optional
import torch
import torch.nn as nn


class ClassificationHead(nn.Module):
    """Linear or multi-layer classification output head generating uncalibrated logits."""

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
        """Projects terminal hidden state [batch_size, in_features] to raw event logits.
        
        If out_features == 1, returns 1D logits tensor [batch_size].
        """
        out = self.head(x)
        if self.out_features == 1 and out.dim() > 1 and out.shape[-1] == 1:
            out = out.squeeze(-1)
        return out
