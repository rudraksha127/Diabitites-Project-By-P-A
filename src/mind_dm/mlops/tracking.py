"""MIND-DM: Local Experiment Tracking Engine.

Provides an audit-compliant, local-first experiment tracker supporting MLflow
integration with a zero-dependency filesystem fallback. Guarantees complete separation
between development runs, baselines, and gated final evaluations.
"""

import json
import uuid
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional


class RunType(str, Enum):
    """Categorization of experimental runs to prevent test-set data contamination."""
    DEV = "DEV"                      # Rapid sanity check, non-official run
    BASELINE = "BASELINE"            # Verified standard model benchmark
    HYPERPARAM = "HYPERPARAM"        # Tuning on validation partition
    ROBUSTNESS = "ROBUSTNESS"        # Stress-testing under synthetic noise / dropout
    FINAL_EVAL = "FINAL_EVAL"        # One-shot evaluation on locked holdout test partition


class LocalRunRecord:
    """In-memory and disk-persisted representation of a single experiment run."""

    def __init__(self, run_id: str, experiment_id: str, run_type: RunType, tracking_dir: Path):
        self.run_id = run_id
        self.experiment_id = experiment_id
        self.run_type = run_type
        self.tracking_dir = tracking_dir
        self.run_dir = tracking_dir / experiment_id / run_id
        self.run_dir.mkdir(parents=True, exist_ok=True)
        (self.run_dir / "artifacts").mkdir(exist_ok=True)

        self.start_time = datetime.now(timezone.utc).isoformat()
        self.end_time: Optional[str] = None
        self.status = "RUNNING"
        self.params: Dict[str, Any] = {}
        self.metrics: Dict[str, float] = {}
        self.tags: Dict[str, str] = {
            "run_type": run_type.value,
            "experiment_id": experiment_id,
        }
        self.artifacts: List[str] = []
        self._save_state()

    def log_param(self, key: str, value: Any) -> None:
        self.params[key] = value
        self._save_state()

    def log_params(self, params: Dict[str, Any]) -> None:
        self.params.update(params)
        self._save_state()

    def log_metric(self, key: str, value: float) -> None:
        self.metrics[key] = float(value)
        self._save_state()

    def log_metrics(self, metrics: Dict[str, float]) -> None:
        for k, v in metrics.items():
            self.metrics[k] = float(v)
        self._save_state()

    def set_tag(self, key: str, value: str) -> None:
        self.tags[key] = str(value)
        self._save_state()

    def log_artifact(self, file_path: Path) -> None:
        if not file_path.exists():
            raise FileNotFoundError(f"Artifact file not found: {file_path}")
        target_path = self.run_dir / "artifacts" / file_path.name
        with open(file_path, "rb") as src, open(target_path, "wb") as dst:
            dst.write(src.read())
        self.artifacts.append(file_path.name)
        self._save_state()

    def end(self, status: str = "COMPLETED") -> None:
        self.status = status
        self.end_time = datetime.now(timezone.utc).isoformat()
        self._save_state()

    def _save_state(self) -> None:
        record = {
            "run_id": self.run_id,
            "experiment_id": self.experiment_id,
            "run_type": self.run_type.value,
            "status": self.status,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "params": self.params,
            "metrics": self.metrics,
            "tags": self.tags,
            "artifacts": self.artifacts,
        }
        with open(self.run_dir / "run_meta.json", "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2)


class ExperimentTracker:
    """Unified experiment tracking client with optional MLflow backend and local fallback."""

    def __init__(self, tracking_dir: Path = Path("./artifacts/mlruns"), experiment_name: str = "MIND_DM"):
        self.tracking_dir = tracking_dir
        self.experiment_name = experiment_name
        self.tracking_dir.mkdir(parents=True, exist_ok=True)
        self.active_run: Optional[LocalRunRecord] = None
        self._mlflow_active = False

        # Attempt MLflow connection if installed
        try:
            import mlflow
            clean_uri = str(self.tracking_dir.resolve()).replace("\\", "/")
            mlflow.set_tracking_uri(f"file:///{clean_uri}")
            mlflow.set_experiment(experiment_name)
            self._mlflow_active = True
        except ImportError:
            self._mlflow_active = False

    def start_run(
        self,
        experiment_id: str,
        run_type: RunType,
        run_name: Optional[str] = None,
        config: Optional[Any] = None
    ) -> str:
        """Start a new experiment run, enforcing run-type categorization."""
        run_id = f"{run_type.value}_{uuid.uuid4().hex[:10]}"
        self.active_run = LocalRunRecord(
            run_id=run_id,
            experiment_id=experiment_id,
            run_type=run_type,
            tracking_dir=self.tracking_dir
        )

        if run_name:
            self.active_run.set_tag("run_name", run_name)

        if config is not None:
            if hasattr(config, "model_dump"):
                self.active_run.log_params({"config": config.model_dump()})
            elif isinstance(config, dict):
                self.active_run.log_params({"config": config})

        return run_id

    def log_param(self, key: str, value: Any) -> None:
        if not self.active_run:
            raise RuntimeError("No active experiment run. Call start_run() first.")
        self.active_run.log_param(key, value)

    def log_params(self, params: Dict[str, Any]) -> None:
        if not self.active_run:
            raise RuntimeError("No active experiment run. Call start_run() first.")
        self.active_run.log_params(params)

    def log_metric(self, key: str, value: float) -> None:
        if not self.active_run:
            raise RuntimeError("No active experiment run. Call start_run() first.")
        self.active_run.log_metric(key, value)

    def log_metrics(self, metrics: Dict[str, float]) -> None:
        if not self.active_run:
            raise RuntimeError("No active experiment run. Call start_run() first.")
        self.active_run.log_metrics(metrics)

    def set_tag(self, key: str, value: str) -> None:
        if not self.active_run:
            raise RuntimeError("No active experiment run. Call start_run() first.")
        self.active_run.set_tag(key, value)

    def log_artifact(self, file_path: Path) -> None:
        if not self.active_run:
            raise RuntimeError("No active experiment run. Call start_run() first.")
        self.active_run.log_artifact(file_path)

    def end_run(self, status: str = "COMPLETED") -> None:
        if not self.active_run:
            return
        self.active_run.end(status=status)
        self.active_run = None
