"""MIND-DM: GRU Model Factory.
Prompt 20/54: Creates standardized GRU regressor or classifier instances from configurations.
"""

from typing import Any, Dict, Union
import torch.nn as nn

from mind_dm.models.gru.gru_regressor import GRURegressor
from mind_dm.models.gru.gru_classifier import GRUClassifier


class GRUModelFactory:
    """Factory creating configured GRU models based on task type and specification."""

    @staticmethod
    def create_model(
        task_type: str,
        config: Dict[str, Any],
    ) -> Union[GRURegressor, GRUClassifier]:
        """Instantiates and returns a GRU regressor or classifier.
        
        Args:
            task_type: Either 'regression' or 'classification'
            config: Hyperparameter dictionary
            
        Returns:
            Configured PyTorch GRU module
        """
        task_type = task_type.lower()
        input_dim = config.get("input_dim")
        if input_dim is None:
            raise ValueError("Configuration must specify 'input_dim'")

        hidden_dim = config.get("hidden_dim", 64)
        num_layers = config.get("num_layers", 1)
        dropout = config.get("dropout", 0.0)
        projection_dim = config.get("projection_dim")
        head_hidden_dim = config.get("head_hidden_dim")
        out_features = config.get("out_features", 1)
        use_packed_sequence = config.get("use_packed_sequence", False)

        if task_type == "regression":
            return GRURegressor(
                input_dim=input_dim,
                hidden_dim=hidden_dim,
                num_layers=num_layers,
                dropout=dropout,
                projection_dim=projection_dim,
                head_hidden_dim=head_hidden_dim,
                out_features=out_features,
                use_packed_sequence=use_packed_sequence,
            )
        elif task_type in ("classification", "binary_classification"):
            return GRUClassifier(
                input_dim=input_dim,
                hidden_dim=hidden_dim,
                num_layers=num_layers,
                dropout=dropout,
                projection_dim=projection_dim,
                head_hidden_dim=head_hidden_dim,
                out_features=out_features,
                use_packed_sequence=use_packed_sequence,
            )
        else:
            raise ValueError(f"Unsupported task_type: '{task_type}'. Must be 'regression' or 'classification'.")
