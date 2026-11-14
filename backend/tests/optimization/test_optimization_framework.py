"""Unit tests for Optuna Optimization Framework, Study Management, and Resumption."""

import tempfile
from pathlib import Path
import optuna
import pytest

from mind_dm.optimization.study_manager import OptimizationStudyManager
from mind_dm.optimization.pruning import create_pruner
from mind_dm.optimization.resource_monitor import OptimizationResourceMonitor


def test_study_creation_and_persistence():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp_dir:
        manager = OptimizationStudyManager(storage_dir=Path(tmp_dir))
        study = manager.create_or_load_study(
            study_name="test_framework_study",
            direction="minimize",
            seed=42,
        )
        assert isinstance(study, optuna.Study)
        assert study.study_name == "test_framework_study"
        assert study.direction == optuna.study.StudyDirection.MINIMIZE

        # Check DB file created
        db_path = Path(tmp_dir) / "optuna_p18.db"
        assert db_path.exists()
        manager.close()


def test_study_resumption():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp_dir:
        manager = OptimizationStudyManager(storage_dir=Path(tmp_dir))

        def dummy_objective(trial):
            x = trial.suggest_float("x", -5.0, 5.0)
            return (x - 1.5) ** 2

        summary1 = manager.run_study(
            study_name="resumable_study",
            objective_fn=dummy_objective,
            direction="minimize",
            n_trials=3,
        )
        assert summary1["total_trials"] == 3

        # Resume study and run 2 more trials
        summary2 = manager.run_study(
            study_name="resumable_study",
            objective_fn=dummy_objective,
            direction="minimize",
            n_trials=2,
        )
        assert summary2["total_trials"] == 5
        assert summary2["best_value"] is not None
        manager.close()


def test_trial_failure_graceful_handling():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp_dir:
        manager = OptimizationStudyManager(storage_dir=Path(tmp_dir))

        def failing_objective(trial):
            if trial.number == 1:
                raise RuntimeError("Simulated failure in objective calculation")
            return 10.0

        summary = manager.run_study(
            study_name="failing_study",
            objective_fn=failing_objective,
            direction="minimize",
            n_trials=3,
        )
        assert summary["failed_trials"] >= 1
        assert summary["completed_trials"] >= 1
        manager.close()


def test_resource_monitor_and_trial_timeout():
    monitor = OptimizationResourceMonitor(trial_timeout_seconds=0.1, study_timeout_seconds=1.0)
    monitor.start_trial()
    import time
    time.sleep(0.15)
    assert monitor.check_trial_timeout() is True
    assert monitor.get_trial_duration() >= 0.10


def test_pruner_creation():
    p1 = create_pruner("median")
    assert isinstance(p1, optuna.pruners.MedianPruner)

    p2 = create_pruner("none")
    assert isinstance(p2, optuna.pruners.NopPruner)
