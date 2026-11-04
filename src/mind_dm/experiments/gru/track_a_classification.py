"""MIND-DM: Track A GRU Glycemic Event Classification Runner.
Prompt 20/54: Predicts impending hypoglycemia and hyperglycemia within 30-minute horizons.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader

from mind_dm.data.sequence.lstm_dataset import CGMSequenceDataset
from mind_dm.data.sequence.sequence_collate import LSTMSequenceCollator
from mind_dm.models.gru.gru_classifier import GRUClassifier
from mind_dm.training.gru_trainer import GRUTrainer
from mind_dm.training.early_stopping import EarlyStopping
from mind_dm.training.checkpoint_manager import GRUCheckpointManager
from mind_dm.training.training_metrics import compute_classification_metrics


class TrackAGRUClassificationRunner:
    """Executes GRU prospective event classification for Track A."""

    def __init__(
        self,
        data_root: Path = Path("data/model_ready"),
        artifacts_dir: Path = Path("artifacts/models/gru"),
        device: Optional[torch.device] = None,
    ):
        self.data_root = data_root
        self.artifacts_dir = artifacts_dir
        self.device = device or torch.device("cpu")
        self.checkpoint_manager = GRUCheckpointManager(checkpoints_dir=artifacts_dir)
        self.collator = LSTMSequenceCollator()

    def run_experiment(
        self,
        dataset_slug: str = "shanghai_t2dm",
        task_col: str = "hypo_any_event_30m",
        hidden_dim: int = 64,
        num_layers: int = 1,
        dropout: float = 0.1,
        learning_rate: float = 1e-3,
        batch_size: int = 32,
        epochs: int = 35,
        patience: int = 8,
        use_pos_weight: bool = True,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """Runs train-validation-test cycle for a single classification task."""
        torch.manual_seed(seed)
        np.random.seed(seed)

        data_dir = self.data_root / "track_a" / dataset_slug
        labels_dir = self.data_root / "labels" / dataset_slug

        train_ds = CGMSequenceDataset(
            tensors_npz_path=data_dir / "train" / "sequence_tensors.npz",
            labels_parquet_path=labels_dir / "train" / "prediction_labels.parquet",
            target_column=task_col,
        )
        val_ds = CGMSequenceDataset(
            tensors_npz_path=data_dir / "validation" / "sequence_tensors.npz",
            labels_parquet_path=labels_dir / "validation" / "prediction_labels.parquet",
            target_column=task_col,
        )
        test_ds = CGMSequenceDataset(
            tensors_npz_path=data_dir / "test" / "sequence_tensors.npz",
            labels_parquet_path=labels_dir / "test" / "prediction_labels.parquet",
            target_column=task_col,
        )

        train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, collate_fn=self.collator)
        val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, collate_fn=self.collator)
        test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, collate_fn=self.collator)

        # Calculate positive class weighting strictly from training partition
        train_targets = train_ds.targets
        pos_count = int(np.sum(train_targets == 1.0))
        neg_count = int(len(train_targets) - pos_count)
        pos_prevalence = float(pos_count / max(1, len(train_targets)))

        criterion = None
        if use_pos_weight and pos_count > 0 and neg_count > 0:
            pw = float(neg_count / pos_count)
            pw = min(pw, 10.0)
            criterion = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor([pw], device=self.device))

        input_dim = train_ds.feature_dim
        model = GRUClassifier(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            dropout=dropout,
        )

        early_stopping = EarlyStopping(patience=patience, mode="min")
        trainer = GRUTrainer(
            model=model,
            task_type="classification",
            criterion=criterion,
            learning_rate=learning_rate,
            device=self.device,
            early_stopping=early_stopping,
            checkpoint_manager=self.checkpoint_manager,
        )

        model_name = f"gru_{dataset_slug}_{task_col}"

        fit_result = trainer.fit(
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=epochs,
            model_name=model_name,
            config=model.get_config(),
            metadata={"dataset": dataset_slug, "task_col": task_col, "pos_prevalence": pos_prevalence},
        )

        # Final Test Evaluation
        y_test_prob, y_test_true = trainer.predict(test_loader)
        test_metrics = compute_classification_metrics(y_test_true, y_test_prob)

        return {
            "model_name": model_name,
            "dataset": dataset_slug,
            "task_col": task_col,
            "input_dim": input_dim,
            "hidden_dim": hidden_dim,
            "num_layers": num_layers,
            "pos_count_train": pos_count,
            "pos_prevalence_train": pos_prevalence,
            "test_sample_count": len(y_test_true),
            "test_positive_count": int(np.sum(y_test_true == 1.0)),
            "best_val_loss": fit_result["best_val_loss"],
            "stopped_epoch": fit_result["stopped_epoch"],
            "total_epochs": fit_result["total_epochs"],
            "test_metrics": test_metrics,
            "history": fit_result["history"],
            "y_test_prob": y_test_prob,
            "y_test_true": y_test_true,
            "parameter_counts": model.count_parameters(),
        }
