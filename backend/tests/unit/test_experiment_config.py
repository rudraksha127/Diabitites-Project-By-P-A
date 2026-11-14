"""Unit tests for MIND-DM Experiment Configuration System."""

from pathlib import Path
import pytest
from pydantic import ValidationError

from mind_dm.mlops.experiment_config import (
    ArchitectureFamily,
    DatasetConfig,
    EvaluationConfig,
    ExperimentConfig,
    ModelConfig,
    PredictionTaskConfig,
    PreprocessingConfig,
    ProjectMetadata,
    ReproducibilityConfig,
    ResearchTrack,
    SplitStrategy,
    TaskType,
)


def test_valid_experiment_template_loads():
    """Verify that the canonical experiment template YAML loads and validates cleanly."""
    template_path = Path("configs/templates/experiment_template.yaml")
    if not template_path.exists():
        template_path = Path("../configs/templates/experiment_template.yaml")
    assert template_path.exists(), "Template file configs/templates/experiment_template.yaml must exist"

    config = ExperimentConfig.from_yaml(template_path)
    assert config.project.project_name == "MIND-DM"
    assert config.project.research_track == ResearchTrack.TRACK_A_CGM
    assert config.task.task_id == "TASK_A"
    assert config.task.task_type == TaskType.REGRESSION
    assert config.model.architecture_family == ArchitectureFamily.TRANSFORMER
    assert config.preprocessing.split_strategy == SplitStrategy.PATIENT_LEVEL_CHRONOLOGICAL
    assert config.reproducibility.random_seed == 42


def test_invalid_experiment_config_raises():
    """Verify that missing mandatory fields or invalid enum values trigger validation errors."""
    with pytest.raises(ValidationError):
        # Missing required task configuration
        ExperimentConfig(
            project=ProjectMetadata(
                research_track=ResearchTrack.TRACK_A_CGM,
                experiment_id="TEST-01",
                description="Test",
                research_question="RQ1"
            ),
            dataset=DatasetConfig(
                dataset_name="Test",
                dataset_version="1.0",
                cohort_definition="Test Cohort",
                population_type="T1D",
                access_tier="Open"
            ),
            # Missing task, preprocessing, model, evaluation
        )
