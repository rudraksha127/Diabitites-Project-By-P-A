"""Unit tests for pipeline orchestrator, recovery checkpoints, and lineage reconciliation."""

from pathlib import Path
import pytest

from mind_dm.data_engineering.pipeline.stage_registry import PipelineStage, STAGE_METADATA
from mind_dm.data_engineering.pipeline.recovery import PipelineRecoveryManager
from mind_dm.data_engineering.pipeline.lineage import LineageReconciler
from mind_dm.data_engineering.pipeline.orchestrator import IntegratedPreprocessingOrchestrator


class TestPipelineOrchestration:
    def test_pipeline_stages(self):
        stages = list(PipelineStage)
        assert len(stages) == 9
        assert stages[0] == PipelineStage.STAGE_01_SCHEMA_VALIDATION
        assert stages[-1] == PipelineStage.STAGE_09_MANIFEST_AND_LINEAGE

    def test_lineage_reconciler(self):
        record = LineageReconciler.audit_reconciliation(
            dataset_id="TEST_COHORT",
            track_id="track_a",
            raw_count=1000,
            canonical_count=980,
            quarantined_count=20,
            duplicate_count=0,
            missing_count=50,
            quality_flagged_count=15,
            imputed_count=0,
            model_ready_windows=200,
        )
        assert record.unexplained_event_loss == 0  # Perfect accounting
        assert record.is_fully_reconciled is True
        d = record.to_dict()
        assert d["dataset_id"] == "TEST_COHORT"
        assert d["unexplained_event_loss"] == 0

    def test_recovery_manager_checkpoint(self, tmp_path):
        mgr = PipelineRecoveryManager(checkpoint_dir=tmp_path / "checkpoints")
        assert not mgr.is_stage_completed("STAGE_1")

        mgr.save_stage_checkpoint("STAGE_1", {"status": "SUCCESS", "records": 100})
        assert mgr.is_stage_completed("STAGE_1")

        # Verify checkpoint file exists on disk
        ckpt_file = tmp_path / "checkpoints" / "STAGE_1_checkpoint.json"
        assert ckpt_file.exists()

    def test_orchestrator_initialization(self):
        orchestrator = IntegratedPreprocessingOrchestrator()
        assert orchestrator.config["pipeline"]["name"] == "MIND_DM_INTEGRATED_PREPROCESSING"
        assert orchestrator.config["pipeline"]["version"] == "1.0.0"
        assert orchestrator.recovery_manager is not None
        assert orchestrator.artifact_manager is not None
