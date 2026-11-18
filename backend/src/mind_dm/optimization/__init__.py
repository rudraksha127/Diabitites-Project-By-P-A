"""MIND-DM Optimization Module.
Prompt 18/54: Systematic hyperparameter optimization & comparative model selection.
"""

from mind_dm.optimization.model_selection import BoostingModelSelector
from mind_dm.optimization.objective_factory import BoostingObjectiveFactory
from mind_dm.optimization.optimization_report import OptimizationReportGenerator
from mind_dm.optimization.pruning import create_pruner
from mind_dm.optimization.resource_monitor import OptimizationResourceMonitor
from mind_dm.optimization.search_spaces import BoostingSearchSpaces
from mind_dm.optimization.study_manager import OptimizationStudyManager
from mind_dm.optimization.trial_callbacks import OptimizationProgressCallback
from mind_dm.optimization.tuning_study import (
    AblationDropResult,
    ComplexityCostProfile,
    MultiSeedStabilityResult,
    ParsimonySelectionMemo,
    TuningTrialResult,
    ValidationOnlyTuningEngine,
)

__all__ = [
    "BoostingSearchSpaces",
    "OptimizationResourceMonitor",
    "create_pruner",
    "OptimizationProgressCallback",
    "BoostingObjectiveFactory",
    "OptimizationStudyManager",
    "BoostingModelSelector",
    "OptimizationReportGenerator",
    "TuningTrialResult",
    "MultiSeedStabilityResult",
    "AblationDropResult",
    "ComplexityCostProfile",
    "ParsimonySelectionMemo",
    "ValidationOnlyTuningEngine",
]
