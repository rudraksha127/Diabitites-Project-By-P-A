"""Unit tests for PredictionTaskContract and TaskRegistry."""

import pytest

from mind_dm.labeling.task_contract import (
    LabelStatus,
    LabelType,
    PredictionTaskContract,
    ResearchTrack,
    TaskStatus,
)
from mind_dm.labeling.task_registry import TaskRegistry


class TestTaskContracts:
    def test_registry_has_tasks(self):
        all_tasks = TaskRegistry.list_all()
        assert len(all_tasks) >= 10

    def test_active_tasks(self):
        active = TaskRegistry.list_active_tasks()
        active_ids = {t.task_id for t in active}
        assert "TASK_A1_GLUCOSE_REGRESSION" in active_ids
        assert "TASK_A3_HYPOGLYCEMIA_PREDICTION" in active_ids
        assert "TASK_A4_HYPERGLYCEMIA_PREDICTION" in active_ids
        assert "TASK_A5_CGM_SUMMARY_ESTIMATION" in active_ids
        assert "TASK_B3_INPATIENT_POOR_GLYCEMIC_CONTROL" in active_ids
        assert "TASK_B4_MEDICATION_AWARE_DETERIORATION" in active_ids

    def test_blocked_tasks(self):
        blocked = TaskRegistry.list_by_status(TaskStatus.BLOCKED)
        blocked_ids = {t.task_id for t in blocked}
        assert "TASK_A3_LEVEL_3_HYPOGLYCEMIA" in blocked_ids
        assert "TASK_B1_HBA1C_REGRESSION" in blocked_ids
        assert "TASK_B5_INCIDENT_CARDIOVASCULAR" in blocked_ids
        assert "TASK_B6_INCIDENT_KIDNEY_DISEASE" in blocked_ids
        assert "TASK_B7_INCIDENT_RETINOPATHY" in blocked_ids

        # Ensure all blocked tasks have blocking reasons
        for t in blocked:
            assert t.blocking_reason is not None
            assert len(t.blocking_reason) > 10

    def test_track_separation(self):
        track_a = TaskRegistry.list_by_track(ResearchTrack.TRACK_A)
        track_b = TaskRegistry.list_by_track(ResearchTrack.TRACK_B)

        assert len(track_a) > 0
        assert len(track_b) > 0
        assert set(t.task_id for t in track_a).isdisjoint(set(t.task_id for t in track_b))

    def test_contract_serialization(self):
        task = TaskRegistry.get("TASK_A1_GLUCOSE_REGRESSION")
        d = task.to_dict()
        assert d["task_id"] == "TASK_A1_GLUCOSE_REGRESSION"
        assert d["research_track"] == "TRACK_A"
        assert d["approval_status"] == "ACTIVE"
        assert "RMSE" in d["evaluation_metrics"]
