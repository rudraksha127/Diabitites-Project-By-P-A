"""MIND-DM: Typed Experiment Configuration System.

Validates and loads hierarchical YAML experiment configurations into immutable
Pydantic v2 structures, supporting scientific reproducibility, auditability, and zero
accidental data leakage.
"""

from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
from pydantic import BaseModel, ConfigDict, Field


class ResearchTrack(str, Enum):
    TRACK_A_CGM = "TRACK_A_CGM"
    TRACK_B_T2D = "TRACK_B_T2D"


class TaskType(str, Enum):
    REGRESSION = "REGRESSION"
    CLASSIFICATION = "CLASSIFICATION"
    SURVIVAL = "SURVIVAL"


class ArchitectureFamily(str, Enum):
    BASELINE = "BASELINE"
    TREE_GBDT = "TREE_GBDT"
    RECURRENT = "RECURRENT"
    CONTINUOUS_TIME = "CONTINUOUS_TIME"
    TRANSFORMER = "TRANSFORMER"
    ENSEMBLE = "ENSEMBLE"


class SplitStrategy(str, Enum):
    PATIENT_LEVEL_CHRONOLOGICAL = "PATIENT_LEVEL_CHRONOLOGICAL"
    PATIENT_GROUPED_K_FOLD = "PATIENT_GROUPED_K_FOLD"
    EXTERNAL_DATASET_HOLDOUT = "EXTERNAL_DATASET_HOLDOUT"


class ProjectMetadata(BaseModel):
    model_config = ConfigDict(frozen=True)

    project_name: str = Field("MIND-DM", description="Project identifier")
    research_track: ResearchTrack = Field(..., description="Track A or Track B")
    experiment_id: str = Field(..., description="Unique experiment identifier")
    description: str = Field(..., description="Scientific objective of this experiment")
    research_question: str = Field(..., description="Target RQ (e.g., RQ1, RQ4, RQ5)")
    config_version: str = Field("1.0.0", description="Configuration schema version")


class DatasetConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    dataset_name: str = Field(..., description="Candidate dataset name")
    dataset_version: str = Field(..., description="Release version")
    manifest_path: Optional[str] = Field(None, description="Path to DatasetManifest JSON")
    cohort_definition: str = Field(..., description="Cohort inclusion description")
    population_type: str = Field(..., description="T1D, T2D, or mixed")
    access_tier: str = Field(..., description="Open, Controlled, or Credentialed DUA")


class PredictionTaskConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    task_id: str = Field(..., description="TASK_A, TASK_B, TASK_C, TASK_D, or TASK_E")
    task_type: TaskType = Field(...)
    target_variable: str = Field(...)
    lookback_window_steps: int = Field(..., ge=1, description="Number of historical time-steps")
    forecast_horizon_steps: int = Field(..., ge=1, description="Steps forward to predict")
    target_thresholds: Dict[str, float] = Field(default_factory=dict)


class PreprocessingConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    missing_data_strategy: str = Field("CONTINUOUS_TIME_DECAY")
    missingness_mechanism: str = Field("EMPIRICAL")
    sampling_frequency_minutes: int = Field(5, ge=1)
    irregular_time_representation: str = Field("TIME_DELTA")
    noise_filter_enabled: bool = Field(True)
    scaling_method: str = Field("ROBUST_SCALER")
    split_strategy: SplitStrategy = Field(SplitStrategy.PATIENT_LEVEL_CHRONOLOGICAL)
    train_ratio: float = Field(0.70, ge=0.1, le=0.9)
    val_ratio: float = Field(0.15, ge=0.05, le=0.5)
    test_ratio: float = Field(0.15, ge=0.05, le=0.5)


class ModelHyperparameters(BaseModel):
    model_config = ConfigDict(frozen=True, extra="allow")

    learning_rate: Optional[float] = None
    batch_size: Optional[int] = None
    max_epochs: Optional[int] = None
    early_stopping_patience: Optional[int] = None
    optimizer: Optional[str] = None
    weight_decay: Optional[float] = None


class ModelConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    algorithm_name: str = Field(...)
    architecture_family: ArchitectureFamily = Field(...)
    hyperparameters: Dict[str, Any] = Field(default_factory=dict)


class EvaluationConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    primary_metric: str = Field(..., description="Main metric for checkpoint selection")
    regression_metrics: List[str] = Field(default_factory=list)
    classification_metrics: List[str] = Field(default_factory=list)
    clarke_error_grid: bool = Field(False)
    parkes_error_grid: bool = Field(False)
    evaluate_calibration: bool = Field(True)
    conformal_prediction: bool = Field(True)
    conformal_alpha: float = Field(0.10, ge=0.01, le=0.5)
    bootstrap_iterations: int = Field(1000, ge=100)
    subgroups: List[str] = Field(default_factory=list)


class ReproducibilityConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    random_seed: int = Field(42, description="Universal pseudo-random seed")
    enforce_deterministic: bool = Field(True)


class ExperimentConfig(BaseModel):
    """Root configuration object representing a completely specified MIND-DM experiment."""
    model_config = ConfigDict(frozen=True)

    project: ProjectMetadata
    dataset: DatasetConfig
    task: PredictionTaskConfig
    preprocessing: PreprocessingConfig
    model: ModelConfig
    evaluation: EvaluationConfig
    reproducibility: ReproducibilityConfig = Field(default_factory=ReproducibilityConfig)

    @classmethod
    def from_yaml(cls, yaml_path: Path) -> "ExperimentConfig":
        """Load and validate an experiment configuration from a YAML file."""
        if not yaml_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {yaml_path}")
        with open(yaml_path, "r", encoding="utf-8") as f:
            raw_data = yaml.safe_load(f)
        return cls(**raw_data)

    def to_yaml(self, output_path: Path) -> None:
        """Write the validated configuration back to YAML."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(self.model_dump(), f, default_flow_style=False, sort_keys=False)
