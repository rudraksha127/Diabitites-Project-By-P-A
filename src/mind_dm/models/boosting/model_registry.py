"""MIND-DM: Gradient Boosting Model Registry & Metadata Manager.

Tracks model versions, algorithmic capabilities, objective mappings, and parameter manifests.
"""

from typing import Any, Dict, List


class BoostingModelRegistry:
    """Central registry and capability directory for gradient boosting model families."""

    _REGISTRY: Dict[str, Dict[str, Any]] = {
        "xgboost": {
            "name": "Extreme Gradient Boosting",
            "developer": "Distributed (Deep) Machine Learning Community (DMLC)",
            "supported_tasks": ["regression", "classification"],
            "native_missing_support": True,
            "categorical_handling": "One-hot or experimental partition",
            "default_tree_method": "hist",
            "default_learning_rate": 0.05,
        },
        "catboost": {
            "name": "Categorical Boosting",
            "developer": "Yandex",
            "supported_tasks": ["regression", "classification"],
            "native_missing_support": True,
            "categorical_handling": "Ordered target statistics / One-hot",
            "default_tree_method": "SymmetricTree",
            "default_learning_rate": 0.05,
        },
        "lightgbm": {
            "name": "Light Gradient Boosting Machine",
            "developer": "Microsoft",
            "supported_tasks": ["regression", "classification"],
            "native_missing_support": True,
            "categorical_handling": "Integer binning and Fisher exact split",
            "default_tree_method": "leaf-wise",
            "default_learning_rate": 0.05,
        },
    }

    @classmethod
    def list_families(cls) -> List[str]:
        return list(cls._REGISTRY.keys())

    @classmethod
    def list_registered_models(cls) -> List[str]:
        """Return list of standard registered model-task pairs."""
        models = []
        for fam, info in cls._REGISTRY.items():
            for task in info["supported_tasks"]:
                models.append(f"{fam}_{task}")
        return models


    @classmethod
    def get_metadata(cls, family: str) -> Dict[str, Any]:
        fam = family.lower()
        if fam not in cls._REGISTRY:
            raise KeyError(f"Boosting family '{family}' not found in registry.")
        return dict(cls._REGISTRY[fam])
