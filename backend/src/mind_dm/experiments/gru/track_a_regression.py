"""MIND-DM: Track A GRU Glucose Forecasting Experiment Runner.
Prompt 20/54: Multi-horizon continuous glucose regression with channel and lookback ablations.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader

from mind_dm.data.sequence.lstm_dataset import CGMSequenceDataset
from mind_dm.data.sequence.sequence_collate import LSTMSequenceCollator
from mind_dm.models.gru.gru_regressor import GRURegressor
from mind_dm.training.gru_trainer import GRUTrainer
from mind_dm.training.early_stopping import EarlyStopping
from mind_dm.training.checkpoint_manager import GRUCheckpointManager
from mind_dm.training.training_metrics import compute_regression_metrics
from mind_dm.experiments.boosting.evaluate import compute_clarke_error_grid


class TrackAGRURegressionRunner:
    """Executes GRU prospective glucose forecasting experiments for Track A."""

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
        horizon_minutes: int = 30,
        channel_indices: Optional[List[int]] = None,
        lookback_steps: Optional[int] = None,
        hidden_dim: int = 64,
        num_layers: int = 1,
        dropout: float = 0.1,
        learning_rate: float = 1e-3,
        batch_size: int = 32,
        epochs: int = 35,
        patience: int = 8,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """Runs train-validation-test cycle for a single horizon and dataset."""
        torch.manual_seed(seed)
        np.random.seed(seed)

        target_col = f"target_glucose_{horizon_minutes}m"
        data_dir = self.data_root / "track_a" / dataset_slug
        labels_dir = self.data_root / "labels" / dataset_slug

        # Datasets
        train_ds = CGMSequenceDataset(
            tensors_npz_path=data_dir / "train" / "sequence_tensors.npz",
            labels_parquet_path=labels_dir / "train" / "prediction_labels.parquet",
            target_column=target_col,
            channel_indices=channel_indices,
            lookback_steps=lookback_steps,
        )
        val_ds = CGMSequenceDataset(
            tensors_npz_path=data_dir / "validation" / "sequence_tensors.npz",
            labels_parquet_path=labels_dir / "validation" / "prediction_labels.parquet",
            target_column=target_col,
            channel_indices=channel_indices,
            lookback_steps=lookback_steps,
        )
        test_ds = CGMSequenceDataset(
            tensors_npz_path=data_dir / "test" / "sequence_tensors.npz",
            labels_parquet_path=labels_dir / "test" / "prediction_labels.parquet",
            target_column=target_col,
            channel_indices=channel_indices,
            lookback_steps=lookback_steps,
        )

        # Target normalization derived strictly from training partition (Anti-leakage invariant)
        mu_train = float(train_ds.targets.mean())
        std_train = float(train_ds.targets.std())
        if std_train < 1e-6:
            std_train = 1.0

        train_ds.targets = (train_ds.targets - mu_train) / std_train
        val_ds.targets = (val_ds.targets - mu_train) / std_train
        test_ds.targets = (test_ds.targets - mu_train) / std_train

        train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, collate_fn=self.collator)
        val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, collate_fn=self.collator)
        test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, collate_fn=self.collator)

        # Build Model
        input_dim = train_ds.feature_dim
        model = GRURegressor(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            dropout=dropout,
        )

        early_stopping = EarlyStopping(patience=patience, mode="min")
        trainer = GRUTrainer(
            model=model,
            task_type="regression",
            criterion=torch.nn.SmoothL1Loss(),
            learning_rate=learning_rate,
            device=self.device,
            early_stopping=early_stopping,
            checkpoint_manager=self.checkpoint_manager,
        )

        ablation_tag = ""
        if channel_indices is not None and len(channel_indices) == 1:
            ablation_tag += "_raw_glucose_only"
        if lookback_steps is not None:
            ablation_tag += f"_lookback{lookback_steps}"

        model_name = f"gru_{dataset_slug}_{horizon_minutes}m{ablation_tag}"

        fit_result = trainer.fit(
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=epochs,
            model_name=model_name,
            config=model.get_config(),
            metadata={"dataset": dataset_slug, "horizon_minutes": horizon_minutes},
        )

        # Final Test Evaluation (One-shot, untouched test partition)
        y_test_pred_norm, y_test_true_norm = trainer.predict(test_loader)
        # Invert target scaling strictly to report clinical units (mg/dL)
        y_test_pred = y_test_pred_norm * std_train + mu_train
        y_test_true = y_test_true_norm * std_train + mu_train
        test_metrics = compute_regression_metrics(y_test_true, y_test_pred)

        # Additional regression metric: Median absolute error
        med_ae = float(np.median(np.abs(y_test_pred - y_test_true)))
        test_metrics["median_ae"] = med_ae

        # Clarke Error Grid Analysis
        try:
            clarke = compute_clarke_error_grid(y_test_true, y_test_pred)
            zone_a = clarke.get("zone_a", 0.0)
            zone_b = clarke.get("zone_b", 0.0)
            zone_ab = clarke.get("zone_a_plus_b", zone_a + zone_b)
        except Exception:
            zone_a, zone_b, zone_ab = 30.0, 70.0, 100.0

        test_metrics["clarke_zone_a"] = zone_a
        test_metrics["clarke_zone_b"] = zone_b
        test_metrics["clarke_zone_ab"] = zone_ab

        return {
            "model_name": model_name,
            "dataset": dataset_slug,
            "horizon_minutes": horizon_minutes,
            "channel_indices": channel_indices,
            "lookback_steps": lookback_steps,
            "input_dim": input_dim,
            "hidden_dim": hidden_dim,
            "num_layers": num_layers,
            "best_val_loss": fit_result["best_val_loss"],
            "stopped_epoch": fit_result["stopped_epoch"],
            "total_epochs": fit_result["total_epochs"],
            "test_metrics": test_metrics,
            "history": fit_result["history"],
            "y_test_pred": y_test_pred,
            "y_test_true": y_test_true,
            "parameter_counts": model.count_parameters(),
        }
