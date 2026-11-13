"""MIND-DM: Pipeline Checkpoint & Recovery Manager.

Guarantees idempotent pipeline re-runs, stage checkpointing,
and safe failure modes when dependencies are missing.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Dict, Optional, Union


class PipelineRecoveryManager:
    """Manages stage checkpoints and verifies dependency availability."""

    def __init__(self, checkpoint_dir: Union[str, Path] = "data/checkpoints/preprocessing") -> None:
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    def save_stage_checkpoint(
        self,
        stage_name: str,
        stage_metadata: Dict[str, Any],
    ) -> Path:
        """Record successful stage completion."""
        chk_file = self.checkpoint_dir / f"{stage_name}_checkpoint.json"
        data = {
            "stage_name": stage_name,
            "completion_timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "COMPLETED",
            "metadata": stage_metadata,
        }
        with open(chk_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return chk_file

    def is_stage_completed(self, stage_name: str) -> bool:
        """Check if stage checkpoint exists and is marked COMPLETED."""
        chk_file = self.checkpoint_dir / f"{stage_name}_checkpoint.json"
        if not chk_file.exists():
            return False
        try:
            with open(chk_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("status") == "COMPLETED"
        except Exception:
            return False

    @staticmethod
    def verify_upstream_artifact(artifact_path: Union[str, Path]) -> bool:
        """Fail-fast check ensuring required upstream files exist before running stage."""
        p = Path(artifact_path)
        if not p.exists():
            raise FileNotFoundError(
                f"Required upstream artifact missing: {p.resolve()}. "
                f"Execute preceding pipeline stage first."
            )
        return True
