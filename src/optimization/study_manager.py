"""MIND-DM: Optuna Study Manager.
Prompt 18/54: Creates, runs, persists, and resumes Optuna optimization studies.
"""

from pathlib import Path
from typing import Callable, Dict, Any, Optional
import optuna
import pandas as pd

from mind_dm.optimization.pruning import create_pruner
from mind_dm.optimization.resource_monitor import OptimizationResourceMonitor
from mind_dm.optimization.trial_callbacks import OptimizationProgressCallback


class OptimizationStudyManager:
    """Manages the lifecycle of hyperparameter optimization studies."""

    def __init__(
        self,
        storage_dir: Path = Path("artifacts/optimization/p18/study_summaries"),
        storage_url: Optional[str] = None,
    ):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.studies: Dict[str, optuna.Study] = {}
        if storage_url is None:
            db_path = self.storage_dir / "optuna_p18.db"
            self.storage_url = f"sqlite:///{db_path.resolve()}"
        else:
            self.storage_url = storage_url

    def create_or_load_study(
        self,
        study_name: str,
        direction: str = "minimize",
        pruner_type: str = "median",
        seed: int = 42,
    ) -> optuna.Study:
        """Instantiates or resumes an Optuna study with persistent storage."""
        if study_name in self.studies:
            return self.studies[study_name]

        pruner = create_pruner(pruner_type)
        sampler = optuna.samplers.TPESampler(seed=seed)

        study = optuna.create_study(
            study_name=study_name,
            storage=self.storage_url,
            load_if_exists=True,
            direction=direction,
            sampler=sampler,
            pruner=pruner,
        )
        self.studies[study_name] = study
        return study

    def get_study(self, study_name: str) -> optuna.Study:
        """Retrieves active or persisted study reference."""
        if study_name in self.studies:
            return self.studies[study_name]
        return self.create_or_load_study(study_name)

    def close(self) -> None:
        """Dispose database engine connections to release file locks."""
        for study in list(self.studies.values()):
            storage = getattr(study, "_storage", None)
            if storage is not None:
                engine = getattr(storage, "scoped_session", None)
                if engine is not None and hasattr(engine, "remove"):
                    try:
                        engine.remove()
                    except Exception:
                        pass
                eng = getattr(storage, "engine", None) or getattr(storage, "_engine", None)
                if eng is not None and hasattr(eng, "dispose"):
                    try:
                        eng.dispose()
                    except Exception:
                        pass


    def run_study(
        self,
        study_name: str,
        objective_fn: Callable[[optuna.Trial], float],
        direction: str = "minimize",
        n_trials: int = 20,
        trial_timeout_seconds: float = 60.0,
        study_timeout_seconds: float = 300.0,
        pruner_type: str = "median",
        seed: int = 42,
        verbose: bool = False,
    ) -> Dict[str, Any]:
        """Executes optimization study under strict resource and budget constraints."""
        study = self.create_or_load_study(
            study_name=study_name,
            direction=direction,
            pruner_type=pruner_type,
            seed=seed,
        )

        monitor = OptimizationResourceMonitor(
            trial_timeout_seconds=trial_timeout_seconds,
            study_timeout_seconds=study_timeout_seconds,
        )
        callback = OptimizationProgressCallback(resource_monitor=monitor, verbose=verbose)

        study.optimize(
            objective_fn,
            n_trials=n_trials,
            timeout=study_timeout_seconds,
            callbacks=[callback],
            catch=(Exception,),
        )

        # Extract study metrics
        completed_trials = [t for t in study.trials if t.state == optuna.trial.TrialState.COMPLETE]
        pruned_trials = [t for t in study.trials if t.state == optuna.trial.TrialState.PRUNED]
        failed_trials = [t for t in study.trials if t.state == optuna.trial.TrialState.FAIL]

        best_trial = study.best_trial if completed_trials else None

        summary = {
            "study_name": study_name,
            "direction": direction,
            "total_trials": len(study.trials),
            "completed_trials": len(completed_trials),
            "pruned_trials": len(pruned_trials),
            "failed_trials": len(failed_trials),
            "best_trial_number": best_trial.number if best_trial else None,
            "best_value": round(best_trial.value, 4) if best_trial and best_trial.value is not None else None,
            "best_params": best_trial.params if best_trial else {},
            "best_user_attrs": best_trial.user_attrs if best_trial else {},
            "elapsed_study_seconds": monitor.get_study_duration(),
        }

        # Save summary CSV
        try:
            trials_df = study.trials_dataframe()
            trials_df.to_csv(self.storage_dir / f"{study_name}_trials.csv", index=False)
        except Exception:
            pass

        return summary
