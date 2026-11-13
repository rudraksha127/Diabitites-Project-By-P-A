"""MIND-DM: Optuna Trial Callbacks & Execution Monitors.
Prompt 18/54: Logs trial progression, tracks best objective values, and enforces early study stops.
"""

from typing import List, Dict, Any, Optional
import optuna
from mind_dm.optimization.resource_monitor import OptimizationResourceMonitor


class OptimizationProgressCallback:
    """Callback for tracking trial status, logging improvements, and checking resource ceilings."""

    def __init__(self, resource_monitor: Optional[OptimizationResourceMonitor] = None, verbose: bool = False):
        self.resource_monitor = resource_monitor
        self.verbose = verbose
        self.best_value: Optional[float] = None
        self.trial_history: List[Dict[str, Any]] = []

    def __call__(self, study: optuna.Study, trial: optuna.trial.FrozenTrial) -> None:
        val = trial.value
        is_best = False
        if val is not None:
            if self.best_value is None:
                self.best_value = val
                is_best = True
            elif study.direction == optuna.study.StudyDirection.MINIMIZE and val < self.best_value:
                self.best_value = val
                is_best = True
            elif study.direction == optuna.study.StudyDirection.MAXIMIZE and val > self.best_value:
                self.best_value = val
                is_best = True

        rec = {
            "trial_number": trial.number,
            "state": trial.state.name,
            "value": trial.value,
            "best_value": self.best_value,
            "is_best": is_best,
            "params": trial.params,
            "datetime_start": trial.datetime_start.isoformat() if trial.datetime_start else None,
            "datetime_complete": trial.datetime_complete.isoformat() if trial.datetime_complete else None,
        }
        self.trial_history.append(rec)

        if self.verbose and is_best:
            print(f"  [+] Trial {trial.number}: New best {study.study_name} objective = {val:.4f}")

        # Check study duration timeout
        if self.resource_monitor and self.resource_monitor.check_study_timeout():
            if self.verbose:
                print(f"  [!] Study budget timeout reached ({self.resource_monitor.study_timeout_seconds}s). Stopping study.")
            study.stop()
