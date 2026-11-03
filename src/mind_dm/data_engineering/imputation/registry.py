"""MIND-DM: Imputation Strategy Registry & Metadata Specifications.

Enforces configurable, non-destructive imputation experiments while ensuring
the native no-imputation baseline remains the benchmark standard.
"""

from enum import Enum
from typing import Any, Dict, List, Optional


class ImputationStrategy(str, Enum):
    """Supported imputation strategies across the research programme."""

    NONE = "NONE"
    FORWARD_FILL = "FORWARD_FILL"
    LINEAR_INTERPOLATION = "LINEAR_INTERPOLATION"
    MEDIAN_MEAN = "MEDIAN_MEAN"
    KNN_IMPUTATION = "KNN_IMPUTATION"
    ITERATIVE_MICE = "ITERATIVE_MICE"
    BRITS = "BRITS"
    SAITS = "SAITS"


IMPUTATION_SPECIFICATIONS: Dict[ImputationStrategy, Dict[str, Any]] = {
    ImputationStrategy.NONE: {
        "name": "Native Missingness / No Imputation",
        "description": "Preserves unobserved positions as NaN or masked sentinels without synthetic values.",
        "is_default": True,
        "requires_training": False,
        "risk": "Zero biological distortion",
    },
    ImputationStrategy.FORWARD_FILL: {
        "name": "Last Observation Carried Forward (LOCF)",
        "description": "Propagates last valid observation across small gaps <= 30 minutes.",
        "is_default": False,
        "requires_training": False,
        "risk": "Masks rapid postprandial surges or acute hypoglycemic declines",
    },
    ImputationStrategy.LINEAR_INTERPOLATION: {
        "name": "Time-Weighted Linear Interpolation",
        "description": "Linear interpolation weighted by elapsed time for gaps <= 45 minutes.",
        "is_default": False,
        "requires_training": False,
        "risk": "Look-ahead bias in prospective settings; assumes constant rate of change",
    },
    ImputationStrategy.MEDIAN_MEAN: {
        "name": "Empirical Median Imputation",
        "description": "Replaces missing values with training-set median.",
        "is_default": False,
        "requires_training": True,
        "risk": "Artificially deflates variance and suppresses covariance structures",
    },
    ImputationStrategy.KNN_IMPUTATION: {
        "name": "K-Nearest Neighbors",
        "description": "Imputes missing features using weighted average of k nearest clinical encounters.",
        "is_default": False,
        "requires_training": True,
        "risk": "High computational complexity on large clinical cohorts",
    },
    ImputationStrategy.ITERATIVE_MICE: {
        "name": "Multivariate Imputation by Chained Equations",
        "description": "Chained regression imputation modeling multivariate clinical dependencies.",
        "is_default": False,
        "requires_training": True,
        "risk": "Parametric model misspecification",
    },
    ImputationStrategy.BRITS: {
        "name": "Bidirectional Recurrent Imputation for Time Series",
        "description": "Deep recurrent neural network estimating missing values bidirectionally.",
        "is_default": False,
        "requires_training": True,
        "risk": "High parameter overhead; requires separate pre-training",
    },
    ImputationStrategy.SAITS: {
        "name": "Self-Attention Imputation for Time Series",
        "description": "Self-attention transformer modeling cross-temporal missingness.",
        "is_default": False,
        "requires_training": True,
        "risk": "Requires large pre-training corpus to avoid overfitting",
    },
}
