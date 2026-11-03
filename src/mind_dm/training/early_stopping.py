"""MIND-DM: PyTorch Early Stopping Manager.
Prompt 19/54: Monitors validation progress and halts training before overfitting occurs.
"""

from typing import Any, Dict, Optional
import copy
import torch
import torch.nn as nn


class EarlyStopping:
    """Early stopping handler with patience and best weight caching."""

    def __init__(
        self,
        patience: int = 10,
        min_delta: float = 1e-4,
        mode: str = "min",
        verbose: bool = False,
    ):
        self.patience = patience
        self.min_delta = min_delta
        self.mode = mode.lower()
        self.verbose = verbose

        self.counter = 0
        self.best_score: Optional[float] = None
        self.best_epoch = 0
        self.early_stop = False
        self.best_state_dict: Optional[Dict[str, Any]] = None

        if self.mode not in ("min", "max"):
            raise ValueError(f"mode must be 'min' or 'max', got {mode}")

    def __call__(self, val_metric: float, model: nn.Module, epoch: int) -> bool:
        """Evaluates current validation score against historical best.
        
        Returns:
            True if early stopping triggered, False otherwise.
        """
        score = -val_metric if self.mode == "min" else val_metric

        if self.best_score is None:
            self.best_score = score
            self.best_epoch = epoch
            self._save_checkpoint(model)
        elif score < self.best_score + self.min_delta:
            self.counter += 1
            if self.counter >= self.patience:
                self.early_stop = True
        else:
            self.best_score = score
            self.best_epoch = epoch
            self._save_checkpoint(model)
            self.counter = 0

        return self.early_stop

    def _save_checkpoint(self, model: nn.Module) -> None:
        """Deep copies model state dict to memory."""
        self.best_state_dict = copy.deepcopy(model.state_dict())

    def restore_best_weights(self, model: nn.Module) -> None:
        """Restores model weights to the best recorded epoch."""
        if self.best_state_dict is not None:
            model.load_state_dict(self.best_state_dict)
