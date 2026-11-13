"""MIND-DM: Track B Longitudinal HbA1c Trajectory Experiment Runner.
Prompt 19/54: Audits Task B1 as BLOCKED on clinical EHR and verifies pipeline compliance via synthetic harness.
"""

from typing import Any, Dict
import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset

from mind_dm.models.lstm.lstm_regressor import LSTMRegressor
from mind_dm.training.lstm_trainer import LSTMTrainer
from mind_dm.training.training_metrics import compute_regression_metrics


class TrackBLSTMRegressionRunner:
    """Manages Task B1 feasibility audit and synthetic software interface verification."""

    @staticmethod
    def audit_task_b1_feasibility() -> Dict[str, Any]:
        """Formally audits Task B1 longitudinal HbA1c trajectory regression on UCI 130."""
        return {
            "task_id": "TASK_B1",
            "task_name": "Longitudinal Outpatient HbA1c Trajectory Prediction",
            "status": "BLOCKED",
            "clinical_rationale": (
                "The UCI 130-US Hospitals dataset consists exclusively of episodic acute inpatient "
                "encounters. Longitudinal quarterly outpatient HbA1c surveillance data across 3, 6, 9, "
                "and 12 months is absent from cross-sectional inpatient records. Fabricating trajectory "
                "targets on inpatient data violates clinical validity."
            ),
            "invariant_reference": "GRAVITAS Invariant 6: Report truth over intent",
        }

    def run_synthetic_verification(self, seed: int = 42) -> Dict[str, Any]:
        """Runs a synthetic verification test ensuring recurrent multi-step regression interface compliance."""
        torch.manual_seed(seed)
        np.random.seed(seed)

        # Generate synthetic clinical longitudinal sequences (e.g. 100 patients, 4 visits, 8 features)
        n_samples = 120
        seq_len = 4
        n_feats = 8

        x_syn = torch.randn(n_samples, seq_len, n_feats)
        # Synthetic target: linear combination of last visit
        y_syn = (x_syn[:, -1, 0] * 1.5 + x_syn[:, -1, 1] * 0.8 + 7.0).float()
        lengths = torch.full((n_samples,), seq_len, dtype=torch.int64)

        train_ds = [
            {"sequence": x_syn[i].numpy(), "label": float(y_syn[i]), "patient_key": f"P{i:03d}"}
            for i in range(80)
        ]
        val_ds = [
            {"sequence": x_syn[i].numpy(), "label": float(y_syn[i]), "patient_key": f"P{i:03d}"}
            for i in range(80, 100)
        ]
        test_ds = [
            {"sequence": x_syn[i].numpy(), "label": float(y_syn[i]), "patient_key": f"P{i:03d}"}
            for i in range(100, 120)
        ]

        from mind_dm.data.sequence.sequence_collate import LSTMSequenceCollator
        collator = LSTMSequenceCollator()

        train_loader = DataLoader(train_ds, batch_size=16, shuffle=True, collate_fn=collator)
        val_loader = DataLoader(val_ds, batch_size=16, shuffle=False, collate_fn=collator)
        test_loader = DataLoader(test_ds, batch_size=16, shuffle=False, collate_fn=collator)

        model = LSTMRegressor(input_dim=n_feats, hidden_dim=32, num_layers=1)
        trainer = LSTMTrainer(
            model=model,
            task_type="regression",
            criterion=torch.nn.MSELoss(),
            learning_rate=1e-2,
            device=torch.device("cpu"),
        )

        trainer.fit(train_loader, val_loader, epochs=15)
        y_pred, y_true = trainer.predict(test_loader)
        metrics = compute_regression_metrics(y_true, y_pred)

        return {
            "audit": self.audit_task_b1_feasibility(),
            "synthetic_verification_metrics": metrics,
            "status": "VERIFIED_COMPLIANT_ON_SYNTHETIC",
        }
