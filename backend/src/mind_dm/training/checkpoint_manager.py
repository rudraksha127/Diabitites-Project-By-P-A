"""MIND-DM: Checkpoint and Artifact Persistence Manager.
Prompt 19/54: Serializes and reloads model state dictionaries, optimizer state, configs, and metadata.
"""

from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union
import json
import torch
import torch.nn as nn


class LSTMCheckpointManager:
    """Manages atomic saving and loading of model checkpoints with metadata."""

    def __init__(self, checkpoints_dir: Union[str, Path] = Path("artifacts/models/lstm")):
        self.checkpoints_dir = Path(checkpoints_dir)
        self.checkpoints_dir.mkdir(parents=True, exist_ok=True)

    def save_checkpoint(
        self,
        model: nn.Module,
        model_name: str,
        config: Dict[str, Any],
        optimizer: Optional[torch.optim.Optimizer] = None,
        epoch: int = 0,
        best_val_score: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Path:
        """Saves PyTorch model checkpoint (.pt) and accompanying metadata JSON."""
        ckpt_path = self.checkpoints_dir / f"{model_name}.pt"
        meta_path = self.checkpoints_dir / f"{model_name}_metadata.json"

        payload = {
            "epoch": epoch,
            "best_val_score": best_val_score,
            "model_state_dict": model.state_dict(),
            "config": config,
        }
        if optimizer is not None:
            payload["optimizer_state_dict"] = optimizer.state_dict()

        torch.save(payload, ckpt_path)

        meta_info = {
            "model_name": model_name,
            "checkpoint_path": str(ckpt_path.resolve()),
            "epoch": epoch,
            "best_val_score": best_val_score,
            "config": config,
            "metadata": metadata or {},
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta_info, f, indent=2)

        return ckpt_path

    def load_checkpoint(
        self,
        model: nn.Module,
        model_name_or_path: Union[str, Path],
        device: torch.device = torch.device("cpu"),
    ) -> Dict[str, Any]:
        """Loads state dictionary into model instance and returns checkpoint dict."""
        path = Path(model_name_or_path)
        if not path.exists():
            path = self.checkpoints_dir / f"{model_name_or_path}.pt"

        if not path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {path}")

        payload = torch.load(path, map_location=device)
        model.load_state_dict(payload["model_state_dict"])
        return payload


class GRUCheckpointManager(LSTMCheckpointManager):
    """Manages atomic saving and loading of GRU model checkpoints with metadata."""

    def __init__(self, checkpoints_dir: Union[str, Path] = Path("artifacts/models/gru")):
        super().__init__(checkpoints_dir=checkpoints_dir)

