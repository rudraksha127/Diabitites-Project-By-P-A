"""Unit tests for Model Selection Policy, Generalization Gap Checks, and Config Hashing."""

import optuna
import pytest

from mind_dm.optimization.model_selection import BoostingModelSelector


def test_model_selection_policy_deterministic_selection():
    study = optuna.create_study(direction="minimize")

    # Add artificial completed trials
    trial0 = study.ask()
    trial0.set_user_attr("generalization_gap", 8.0)
    study.tell(trial0, 52.0)

    trial1 = study.ask()
    trial1.set_user_attr("generalization_gap", 4.5)
    study.tell(trial1, 49.5)

    trial2 = study.ask()
    trial2.set_user_attr("generalization_gap", 12.0)
    study.tell(trial2, 54.0)

    selector = BoostingModelSelector()
    selected = selector.select_best_configuration(study, task_type="regression")

    assert selected["selected_trial_number"] == trial1.number
    assert selected["selected_validation_value"] == pytest.approx(49.5)
    assert "configuration_hash" in selected
    assert len(selected["configuration_hash"]) == 16
    assert selected["selection_status"] == "FROZEN_FOR_TEST_EVALUATION"


def test_model_selection_rejects_empty_study():
    study = optuna.create_study(direction="minimize")
    selector = BoostingModelSelector()
    with pytest.raises(ValueError, match="No completed trials found"):
        selector.select_best_configuration(study)


def test_model_selection_filter_divergent_gap():
    study = optuna.create_study(direction="minimize")

    # Trial 0 has lower val loss (48.0) but massive generalization gap (40.0) -> overfitted
    t0 = study.ask()
    t0.set_user_attr("generalization_gap", 40.0)
    study.tell(t0, 48.0)

    # Trial 1 has slightly higher val loss (49.0) but tiny gap (3.0) -> stable
    t1 = study.ask()
    t1.set_user_attr("generalization_gap", 3.0)
    study.tell(t1, 49.0)

    selector = BoostingModelSelector(max_generalization_gap_ratio=0.50)
    selected = selector.select_best_configuration(study, task_type="regression")

    # Divergent trial is rejected in favor of stable trial
    assert selected["selected_trial_number"] == t1.number
