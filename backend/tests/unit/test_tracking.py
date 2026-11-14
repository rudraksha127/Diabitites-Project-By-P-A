"""Unit tests for MIND-DM Experiment Tracking Engine."""

import tempfile
from pathlib import Path
from mind_dm.mlops.tracking import ExperimentTracker, RunType


def test_experiment_tracker_run_lifecycle():
    """Verify complete experiment run lifecycle: start, log params, log metrics, end."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tracking_dir = Path(tmp_dir)
        tracker = ExperimentTracker(tracking_dir=tracking_dir, experiment_name="TEST_EXP")

        # Start a baseline run
        run_id = tracker.start_run(
            experiment_id="EXP-A01",
            run_type=RunType.BASELINE,
            run_name="ArimaBaseline"
        )
        assert run_id.startswith("BASELINE_")

        # Log parameters and metrics
        tracker.log_param("order", [2, 1, 0])
        tracker.log_params({"lookback_steps": 24, "horizon_steps": 6})
        tracker.log_metric("mae", 16.5)
        tracker.log_metrics({"rmse": 22.1, "cega_zone_a": 82.5})
        tracker.set_tag("cohort", "ShanghaiT1DM")

        # Log a dummy artifact
        artifact_file = tracking_dir / "plot.txt"
        artifact_file.write_text("DUMMY_PLOT_DATA")
        tracker.log_artifact(artifact_file)

        # End run
        tracker.end_run(status="COMPLETED")
        assert tracker.active_run is None

        # Verify disk persistence
        run_meta_file = tracking_dir / "EXP-A01" / run_id / "run_meta.json"
        assert run_meta_file.exists()

        import json
        with open(run_meta_file, "r") as f:
            meta = json.load(f)

        assert meta["run_id"] == run_id
        assert meta["run_type"] == "BASELINE"
        assert meta["status"] == "COMPLETED"
        assert meta["metrics"]["mae"] == 16.5
        assert meta["params"]["lookback_steps"] == 24
        assert "plot.txt" in meta["artifacts"]
