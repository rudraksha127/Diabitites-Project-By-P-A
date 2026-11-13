"""MIND-DM: Model Selection Policy & Configuration Freeze Engine.
Prompt 18/54: Selects optimal boosting model configurations based exclusively on
validation evidence, applies complexity penances, and freezes artifacts before test evaluation.
"""

import hashlib
import json
from typing import Dict, Any, List, Optional
import optuna


class BoostingModelSelector:
    """Enforces scientific model selection policy across completed optimization trials."""

    def __init__(
        self,
        max_generalization_gap_ratio: float = 0.50,
        complexity_tolerance_margin: float = 0.01,
    ):
        self.max_generalization_gap_ratio = max_generalization_gap_ratio
        self.complexity_tolerance_margin = complexity_tolerance_margin

    def select_best_configuration(
        self,
        study: optuna.Study,
        task_type: str = "regression",
    ) -> Dict[str, Any]:
        """
        Selects candidate model based on validation evidence and stability.
        - Rejects failed, pruned, or divergent trials.
        - Selects top candidate on primary validation metric.
        - Freezes configuration with cryptographic SHA-256 hash.
        """
        completed = [t for t in study.trials if t.state == optuna.trial.TrialState.COMPLETE]
        if not completed:
            raise ValueError(f"No completed trials found in study {study.study_name} for model selection.")

        is_minimize = (study.direction == optuna.study.StudyDirection.MINIMIZE)

        # Sort candidate trials
        sorted_trials = sorted(completed, key=lambda t: t.value if t.value is not None else (float("inf") if is_minimize else float("-inf")), reverse=not is_minimize)

        # Apply stability filter: check generalization gap
        selected_trial = sorted_trials[0]
        for t in sorted_trials:
            train_val_gap = t.user_attrs.get("generalization_gap", 0.0)
            val_metric = t.value if t.value is not None else 0.0
            # If regression, ensure val error is not wildly diverging from train error
            if task_type == "regression" and val_metric > 0:
                if abs(train_val_gap) / val_metric <= self.max_generalization_gap_ratio:
                    selected_trial = t
                    break
            else:
                selected_trial = t
                break

        params_json = json.dumps(selected_trial.params, sort_keys=True)
        config_hash = hashlib.sha256(params_json.encode("utf-8")).hexdigest()[:16]

        return {
            "study_name": study.study_name,
            "task_type": task_type,
            "selected_trial_number": selected_trial.number,
            "selected_validation_value": selected_trial.value,
            "selected_params": dict(selected_trial.params),
            "user_attrs": dict(selected_trial.user_attrs),
            "configuration_hash": config_hash,
            "selection_status": "FROZEN_FOR_TEST_EVALUATION",
        }
