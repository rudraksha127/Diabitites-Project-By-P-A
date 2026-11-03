"""MIND-DM: LSTM Classifier Architecture.
Prompt 19/54: Recurrent model for clinical event risk prediction (hypoglycemia, hyperglycemia, readmission).
"""

from typing import Any, Dict, Optional
import torch

from mind_dm.models.lstm.lstm_base import BaseLSTMModel
from mind_dm.models.lstm.components.classification_head import ClassificationHead


class LSTMClassifier(BaseLSTMModel):
    """LSTM model equipped with a classification head outputting raw logits and sigmoid probabilities."""

    def __init__(
        self,
        input_dim: int,
        hidden_dim: int = 64,
        num_layers: int = 1,
        dropout: float = 0.0,
        projection_dim: Optional[int] = None,
        head_hidden_dim: Optional[int] = None,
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

        self.head = ClassificationHead(
            in_features=hidden_dim,
            hidden_dim=head_hidden_dim,
            out_features=out_features,
            dropout=dropout,
        )

    def forward(
        self,
        x: torch.Tensor,
        lengths: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Forward pass returning raw unnormalized logits for BCEWithLogitsLoss.
        
        Args:
            x: Input sequence tensor [batch_size, seq_len, input_dim]
            lengths: Optional tensor [batch_size] of valid sequence lengths.
            
        Returns:
            Logits tensor [batch_size] (if out_features=1) or [batch_size, out_features]
        """
        last_hidden, _ = self.encode(x, lengths=lengths)
        return self.head(last_hidden)

    def predict_proba(
        self,
        x: torch.Tensor,
        lengths: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Inference method returning calibrated sigmoid probability estimates.
        
        Args:
            x: Input sequence tensor [batch_size, seq_len, input_dim]
            lengths: Optional tensor [batch_size] of valid sequence lengths.
            
        Returns:
            Probabilities in [0.0, 1.0] [batch_size] (if out_features=1)
        """
        logits = self.forward(x, lengths=lengths)
        return torch.sigmoid(logits)

    def get_config(self) -> Dict[str, Any]:
        """Extends base configuration with classification head parameters."""
        cfg = super().get_config()
        cfg.update({
            "task_type": "classification",
            "head_hidden_dim": self.head_hidden_dim,
            "out_features": self.out_features,
        })
        return cfg
