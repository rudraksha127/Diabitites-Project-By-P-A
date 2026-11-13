"""MIND-DM: PyTorch LSTM Trainer.
Prompt 19/54: Robust, reproducible training loop with early stopping, gradient clipping, and metric logging.
"""

from typing import Any, Callable, Dict, List, Optional, Tuple
import time
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from mind_dm.training.early_stopping import EarlyStopping
from mind_dm.training.checkpoint_manager import LSTMCheckpointManager
from mind_dm.training.training_metrics import (
    compute_regression_metrics,
    compute_classification_metrics,
)


class LSTMTrainer:
    """Configurable trainer for recurrent LSTM neural models."""

    def __init__(
        self,
        model: nn.Module,
        task_type: str = "regression",
        criterion: Optional[nn.Module] = None,
        optimizer: Optional[torch.optim.Optimizer] = None,
        learning_rate: float = 1e-3,
        weight_decay: float = 1e-4,
        gradient_clip_norm: float = 1.0,
        device: Optional[torch.device] = None,
        early_stopping: Optional[EarlyStopping] = None,
        checkpoint_manager: Optional[LSTMCheckpointManager] = None,
        verbose: bool = False,
    ):
        self.device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = model.to(self.device)
        self.task_type = task_type.lower()
        self.gradient_clip_norm = gradient_clip_norm
        self.early_stopping = early_stopping
        self.checkpoint_manager = checkpoint_manager
        self.verbose = verbose

        # Loss function
        if criterion is not None:
            self.criterion = criterion
        elif self.task_type == "regression":
            self.criterion = nn.SmoothL1Loss()  # Huber loss
        elif self.task_type in ("classification", "binary_classification"):
            self.criterion = nn.BCEWithLogitsLoss()
        else:
            raise ValueError(f"Unknown task_type: {task_type}")

        # Optimizer
        if optimizer is not None:
            self.optimizer = optimizer
        else:
            self.optimizer = torch.optim.AdamW(
                self.model.parameters(),
                lr=learning_rate,
                weight_decay=weight_decay,
            )

    def train_epoch(self, dataloader: DataLoader) -> Tuple[float, float]:
        """Runs one full training epoch over dataloader."""
        self.model.train()
        total_loss = 0.0
        total_batches = 0
        total_grad_norm = 0.0

        for batch in dataloader:
            x = batch["x"].to(self.device)
            lengths = batch["lengths"].to(self.device)
            y = batch["y"].to(self.device)

            self.optimizer.zero_grad()
            preds = self.model(x, lengths=lengths)
            loss = self.criterion(preds, y)
            loss.backward()

            # Gradient clipping to prevent gradient explosion
            if self.gradient_clip_norm > 0.0:
                grad_norm = torch.nn.utils.clip_grad_norm_(
                    self.model.parameters(),
                    max_norm=self.gradient_clip_norm,
                )
                total_grad_norm += float(grad_norm.item() if hasattr(grad_norm, "item") else grad_norm)

            self.optimizer.step()

            total_loss += float(loss.item())
            total_batches += 1

        avg_loss = total_loss / max(1, total_batches)
        avg_grad_norm = total_grad_norm / max(1, total_batches)
        return avg_loss, avg_grad_norm

    def evaluate(self, dataloader: DataLoader) -> Tuple[float, np.ndarray, np.ndarray]:
        """Evaluates model across dataloader without computing gradients."""
        self.model.eval()
        total_loss = 0.0
        total_batches = 0
        all_preds = []
        all_targets = []

        with torch.no_grad():
            for batch in dataloader:
                x = batch["x"].to(self.device)
                lengths = batch["lengths"].to(self.device)
                y = batch["y"].to(self.device)

                preds = self.model(x, lengths=lengths)
                loss = self.criterion(preds, y)

                total_loss += float(loss.item())
                total_batches += 1

                # If classification, apply sigmoid for probability outputs
                if self.task_type in ("classification", "binary_classification"):
                    eval_preds = torch.sigmoid(preds).cpu().numpy()
                else:
                    eval_preds = preds.cpu().numpy()

                all_preds.append(eval_preds)
                all_targets.append(y.cpu().numpy())

        avg_loss = total_loss / max(1, total_batches)
        y_pred = np.concatenate(all_preds, axis=0) if all_preds else np.array([])
        y_true = np.concatenate(all_targets, axis=0) if all_targets else np.array([])

        return avg_loss, y_pred, y_true

    def fit(
        self,
        train_loader: DataLoader,
        val_loader: DataLoader,
        epochs: int = 50,
        model_name: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Trains model with validation evaluation and early stopping."""
        history: Dict[str, List[Any]] = {
            "epoch": [],
            "train_loss": [],
            "val_loss": [],
            "grad_norm": [],
            "epoch_duration_s": [],
        }

        best_val_loss = float("inf")
        stopped_epoch = epochs

        for epoch in range(1, epochs + 1):
            t0 = time.time()
            train_loss, grad_norm = self.train_epoch(train_loader)
            val_loss, y_val_pred, y_val_true = self.evaluate(val_loader)
            dur = time.time() - t0

            history["epoch"].append(epoch)
            history["train_loss"].append(train_loss)
            history["val_loss"].append(val_loss)
            history["grad_norm"].append(grad_norm)
            history["epoch_duration_s"].append(dur)

            if val_loss < best_val_loss:
                best_val_loss = val_loss
                if self.checkpoint_manager is not None and model_name is not None:
                    self.checkpoint_manager.save_checkpoint(
                        model=self.model,
                        model_name=model_name,
                        config=config or {},
                        optimizer=self.optimizer,
                        epoch=epoch,
                        best_val_score=best_val_loss,
                        metadata=metadata,
                    )

            if self.verbose:
                print(
                    f"Epoch {epoch:03d}/{epochs:03d} | "
                    f"Train Loss: {train_loss:.4f} | "
                    f"Val Loss: {val_loss:.4f} | "
                    f"Grad Norm: {grad_norm:.3f} | "
                    f"Time: {dur:.2f}s"
                )

            if self.early_stopping is not None:
                if self.early_stopping(val_loss, self.model, epoch):
                    stopped_epoch = epoch
                    if self.verbose:
                        print(f"Early stopping triggered at epoch {epoch}")
                    break

        # Restore best weights if early stopping was used
        if self.early_stopping is not None:
            self.early_stopping.restore_best_weights(self.model)

        return {
            "history": history,
            "best_val_loss": best_val_loss,
            "stopped_epoch": stopped_epoch,
            "total_epochs": len(history["epoch"]),
        }

    def predict(self, test_loader: DataLoader) -> Tuple[np.ndarray, np.ndarray]:
        """Computes predictions over a test dataset."""
        _, y_pred, y_true = self.evaluate(test_loader)
        return y_pred, y_true
