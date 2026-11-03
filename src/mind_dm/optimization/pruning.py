"""MIND-DM: Trial Pruning Configuration.
Prompt 18/54: Provides automated early termination of unpromising trials.
"""

from typing import Optional
import optuna


def create_pruner(
    pruner_type: str = "median",
    n_startup_trials: int = 5,
    n_warmup_steps: int = 10,
    interval_steps: int = 1,
) -> optuna.pruners.BasePruner:
    """Instantiates configured Optuna trial pruner."""
    ptype = pruner_type.lower()
    if ptype == "median":
        return optuna.pruners.MedianPruner(
            n_startup_trials=n_startup_trials,
            n_warmup_steps=n_warmup_steps,
            interval_steps=interval_steps,
        )
    elif ptype in ["none", "nop", "disabled"]:
        return optuna.pruners.NopPruner()
    elif ptype == "hyperband":
        return optuna.pruners.HyperbandPruner(
            min_resource=n_warmup_steps,
            max_resource="auto",
        )
    else:
        return optuna.pruners.MedianPruner()
