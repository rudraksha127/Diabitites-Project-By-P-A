"""MIND-DM: LSTM Regressor Architecture.
Prompt 19/54: Recurrent model for continuous glucose forecasting and longitudinal clinical trajectory regression.
"""

from typing import Any

import torch

from mind_dm.models.lstm.components.regression_head import RegressionHead
from mind_dm.models.lstm.lstm_base import BaseLSTMModel


class LSTMRegressor(BaseLSTMModel):
    """LSTM model equipped with a regression output head for continuous targets."""

    def __init__(
        self,
        input_dim: int,
        hidden_dim: int = 64,
        num_layers: int = 1,
        dropout: float = 0.0,
        projection_dim: int | None = None,
        head_hidden_dim: int | None = None,
        out_features: int = 1,
        use_packed_sequence: bool = False,
    ):
        super().__init__(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            dropout=dropout,
            projection_dim=projection_dim,
            use_packed_sequence=use_packed_sequence,
        )
        self.head_hidden_dim = head_hidden_dim
        self.out_features = out_features

        self.head = RegressionHead(
            in_features=hidden_dim,
            hidden_dim=head_hidden_dim,
            out_features=out_features,
            dropout=dropout,
        )

    def forward(
        self,
        x: torch.Tensor,
        lengths: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """Forward pass predicting continuous values from historical sequences.
        
        Args:
            x: Input sequence tensor [batch_size, seq_len, input_dim]
            lengths: Optional tensor [batch_size] of valid sequence lengths.
            
        Returns:
            Continuous predictions [batch_size] (if out_features=1) or [batch_size, out_features]
        """
        last_hidden, _ = self.encode(x, lengths=lengths)
        return self.head(last_hidden)

    def get_config(self) -> dict[str, Any]:
        """Extends base configuration with regression head parameters."""
        cfg = super().get_config()
        cfg.update({
            "task_type": "regression",
            "head_hidden_dim": self.head_hidden_dim,
            "out_features": self.out_features,
        })
        return cfg
