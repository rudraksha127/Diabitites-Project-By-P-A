"""MIND-DM: Track B LSTM Clinical Classification Runner.
Prompt 19/54: Inpatient readmission (Task B4 Model A vs Model B) and acute severe glycemia (Task B3).
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader

from mind_dm.data.sequence.lstm_dataset import ClinicalSequenceDataset
from mind_dm.data.sequence.sequence_collate import LSTMSequenceCollator
from mind_dm.models.lstm.lstm_classifier import LSTMClassifier
from mind_dm.training.lstm_trainer import LSTMTrainer
from mind_dm.training.early_stopping import EarlyStopping
from mind_dm.training.checkpoint_manager import LSTMCheckpointManager
from mind_dm.training.training_metrics import compute_classification_metrics


class TrackBLSTMClassificationRunner:
    """Executes LSTM clinical classification experiments on UCI 130 inpatient data."""

    def __init__(
        self,
        data_root: Path = Path("data/model_ready"),
        artifacts_dir: Path = Path("artifacts/models/lstm"),
        device: Optional[torch.device] = None,
    ):
        self.data_root = data_root
        self.artifacts_dir = artifacts_dir
        self.device = device or torch.device("cpu")
        self.checkpoint_manager = LSTMCheckpointManager(checkpoints_dir=artifacts_dir)
        self.collator = LSTMSequenceCollator()

    def run_experiment(
        self,
        task_name: str = "TASK_B4",
        variant: str = "MODEL_B_MED_ENRICHED",
        hidden_dim: int = 64,
        num_layers: int = 1,
        dropout: float = 0.2,
        learning_rate: float = 1e-3,
        batch_size: int = 64,
        epochs: int = 30,
        patience: int = 8,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """Runs train-validation-test cycle for UCI 130 classification task."""
        torch.manual_seed(seed)
        np.random.seed(seed)

        data_dir = self.data_root / "track_b" / "uci_130"
        labels_dir = self.data_root / "labels" / "uci_130"

        if task_name == "TASK_B4":
            target_col = "readmission_30d_target"
        elif task_name == "TASK_B3":
            target_col = "severe_glycemic_control_event"
        else:
            raise ValueError(f"Unknown task: {task_name}")

        # Feature selection based on Model A (clinical) vs Model B (med-enriched)
        # Inspect columns
        df_sample = pd.read_parquet(data_dir / "train" / "tabular_encounters.parquet")
        all_cols = df_sample.columns.tolist()

        if variant == "MODEL_A_CLINICAL":
            # Exclude medication columns
            med_keywords = ["med", "insulin", "metformin", "glipizide", "glyburide", "change", "diabetesMed"]
            feature_cols = [c for c in all_cols if not any(k in c.lower() for k in med_keywords)]
        else:
            # Model B: All available features including medication encodings
            feature_cols = all_cols

        train_ds = ClinicalSequenceDataset(
            features_parquet_path=data_dir / "train" / "tabular_encounters.parquet",
            labels_parquet_path=labels_dir / "train" / "prediction_labels.parquet",
            target_column=target_col,
            feature_columns=feature_cols,
        )
        val_ds = ClinicalSequenceDataset(
            features_parquet_path=data_dir / "validation" / "tabular_encounters.parquet",
            labels_parquet_path=labels_dir / "validation" / "prediction_labels.parquet",
            target_column=target_col,
            feature_columns=feature_cols,
        )
        test_ds = ClinicalSequenceDataset(
            features_parquet_path=data_dir / "test" / "tabular_encounters.parquet",
            labels_parquet_path=labels_dir / "test" / "prediction_labels.parquet",
            target_column=target_col,
            feature_columns=feature_cols,
        )

        train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, collate_fn=self.collator)
        val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, collate_fn=self.collator)
        test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, collate_fn=self.collator)

        # Class weighting strictly from training partition
        pos_count = int(np.sum(train_ds.targets == 1.0))
        neg_count = int(len(train_ds.targets) - pos_count)
        pos_weight = float(neg_count / max(1, pos_count))
        pos_weight = min(pos_weight, 10.0)

        criterion = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor([pos_weight], device=self.device))

        input_dim = train_ds.feature_dim
        model = LSTMClassifier(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            dropout=dropout,
        )

        early_stopping = EarlyStopping(patience=patience, mode="min")
        trainer = LSTMTrainer(
            model=model,
            task_type="classification",
            criterion=criterion,
            learning_rate=learning_rate,
            device=self.device,
            early_stopping=early_stopping,
            checkpoint_manager=self.checkpoint_manager,
        )

        model_name = f"lstm_uci130_{task_name}_{variant}"
        fit_result = trainer.fit(
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=epochs,
            model_name=model_name,
            config=model.get_config(),
            metadata={"task": task_name, "variant": variant, "feature_dim": input_dim},
        )

        # Frozen test evaluation
        y_test_prob, y_test_true = trainer.predict(test_loader)
        test_metrics = compute_classification_metrics(y_test_true, y_test_prob)
        test_metrics["prevalence"] = float(np.mean(y_test_true))

        return {
            "model_name": model_name,
            "task_name": task_name,
            "variant": variant,
            "feature_dim": input_dim,
            "hidden_dim": hidden_dim,
            "best_val_loss": fit_result["best_val_loss"],
            "stopped_epoch": fit_result["stopped_epoch"],
            "test_metrics": test_metrics,
            "history": fit_result["history"],
            "y_test_prob": y_test_prob,
            "y_test_true": y_test_true,
        }
