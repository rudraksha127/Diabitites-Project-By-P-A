"""MIND-DM: GRU Inference Engine & Clinical Validation Interface.
Prompt 20/54: Strict validation, inference execution, and clinical safety guardrails.
"""

from typing import Any, Dict, List, Optional, Union
import numpy as np
import torch
import torch.nn as nn

from mind_dm.data.sequence.sequence_validation import validate_sequence_tensor


class GRUInferenceEngine:
    """Production-grade inference interface for recurrent GRU models with runtime validation."""

    def __init__(
        self,
        model: nn.Module,
        model_name: str,
        task_type: str,
        horizon_minutes: Optional[int] = None,
        model_version: str = "1.0.0",
        device: Optional[torch.device] = None,
    ):
        self.device = device or torch.device("cpu")
        self.model = model.to(self.device)
        self.model.eval()
        self.model_name = model_name
        self.task_type = task_type.lower()
        self.horizon_minutes = horizon_minutes
        self.model_version = model_version

    def predict_sequence(
        self,
        sequence: Union[np.ndarray, torch.Tensor],
        valid_length: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Runs safe inference on a single sequence [seq_len, num_features] or batch [batch, seq, feat].
        
        Clinical Guardrails:
            - Validates tensor integrity (no NaNs, no Infs).
            - Classification outputs raw probabilities; does NOT generate automatic diagnosis or prescription.
            - Fails safely on dimension mismatches.
        """
        # Convert to torch tensor if numpy
        if isinstance(sequence, np.ndarray):
            x = torch.from_numpy(sequence).to(torch.float32)
        else:
            x = sequence.to(torch.float32)

        # Ensure 3D shape [1, seq_len, num_features] if passed as 2D
        if x.dim() == 2:
            x = x.unsqueeze(0)

        # Validate input
        try:
            validate_sequence_tensor(
                x,
                lengths=torch.tensor([valid_length]) if valid_length is not None else None,
                expected_dim=self.model.input_dim if hasattr(self.model, "input_dim") else None,
            )
            validation_status = "VALID"
            validation_message = "All structural and numerical checks passed"
        except Exception as e:
            return {
                "prediction": None,
                "task_type": self.task_type,
                "horizon_minutes": self.horizon_minutes,
                "model_name": self.model_name,
                "model_version": self.model_version,
                "input_validation_status": "FAILED",
                "error_message": str(e),
                "clinical_warning": "Prediction rejected due to invalid input data",
            }

        x = x.to(self.device)
        lengths_tensor = (
            torch.tensor([valid_length], dtype=torch.int64, device=self.device)
            if valid_length is not None
            else None
        )

        with torch.no_grad():
            if self.task_type in ("classification", "binary_classification"):
                if hasattr(self.model, "predict_proba"):
                    prob = self.model.predict_proba(x, lengths=lengths_tensor)
                else:
                    logits = self.model(x, lengths=lengths_tensor)
                    prob = torch.sigmoid(logits)
                pred_value = float(prob.cpu().squeeze().item())
            else:
                pred = self.model(x, lengths=lengths_tensor)
                pred_value = float(pred.cpu().squeeze().item())

        return {
            "prediction": pred_value,
            "task_type": self.task_type,
            "horizon_minutes": self.horizon_minutes,
            "model_name": self.model_name,
            "model_version": self.model_version,
            "input_validation_status": validation_status,
            "validation_message": validation_message,
            "clinical_guardrail": (
                "Raw numerical model estimate only. Strictly not a clinical recommendation, "
                "treatment order, or standalone diagnostic."
            ),
        }
