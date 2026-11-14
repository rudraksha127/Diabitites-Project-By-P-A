"""Tests for MIND-DM Machine-Readable Dataset Registry Schema."""

from pathlib import Path
import yaml

from tests.paths import REPO_ROOT


def test_dataset_registry_structure_and_completeness():
    """Verify that dataset_registry.yaml exists, parses, and contains all audited candidates."""
    registry_path = REPO_ROOT / "configs/datasets/dataset_registry.yaml"
    assert registry_path.exists(), "configs/datasets/dataset_registry.yaml must exist"

    with open(registry_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    assert "datasets" in data
    datasets = data["datasets"]
    assert len(datasets) == 9

    required_keys = [
        "shanghai_t1dm", "shanghai_t2dm", "diatrend", "hupa_ucm",
        "glucose_ml", "diamond_trial", "sidiap", "mimic_iv", "uci_130_us_hospitals"
    ]
    for key in required_keys:
        assert key in datasets, f"Dataset key '{key}' missing from registry"
        entry = datasets[key]
        assert "id" in entry
        assert "name" in entry
        assert "research_track" in entry
        assert "license" in entry
        assert "access_tier" in entry
        assert "population" in entry
        assert "observation_structure" in entry
        assert "key_variables" in entry

    # Verify Glucose-ML has 10 constituent subsets mapped
    glucose_ml = datasets["glucose_ml"]
    subsets = glucose_ml["key_variables"]["constituent_subsets"]
    assert len(subsets) == 10
    subset_names = " ".join(subsets)
    assert "OhioT1DM" in subset_names
    assert "D1NAMO" in subset_names
    assert "Hall" in subset_names
    assert "ShanghaiT1DM" in subset_names
    assert "ShanghaiT2DM" in subset_names
    assert "DiaTrend" in subset_names
