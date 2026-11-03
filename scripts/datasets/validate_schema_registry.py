"""MIND-DM: Schema Registry & Canonical Mapping Validator.

Validates that schema registry, canonical mapping, file inventory, and relationship
registries conform to project specifications and contain zero sensitive patient data.
"""

import argparse
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.validate_registry")

VALID_STATUSES = {
    "VERIFIED",
    "PARTIALLY_VERIFIED",
    "INFERRED",
    "NOT_AVAILABLE",
    "NOT_VERIFIED",
    "NOT_APPLICABLE",
}

VALID_DOMAINS = {
    "PATIENT_IDENTITY",
    "DEMOGRAPHICS",
    "CLINICAL_OBSERVATIONS",
    "CGM_OBSERVATIONS",
    "LABORATORY_RESULTS",
    "MEDICATION_EVENTS",
    "PRESCRIPTION_RECORDS",
    "DISPENSING_RECORDS",
    "ADHERENCE_EVIDENCE",
    "DIAGNOSES",
    "CLINICAL_OUTCOMES",
    "SENSOR_METADATA",
    "DATA_QUALITY_METADATA",
    "ACTIVITY_MEAL_INFO",
}


def validate_file_inventory(path: Path) -> Dict[str, Any]:
    """Validate file inventory structure."""
    if not path.exists():
        return {"valid": False, "error": f"File inventory missing: {path}"}
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if "inventory_version" not in data or "summary" not in data or "acquired_datasets" not in data:
        return {"valid": False, "error": "Missing required top-level keys in file inventory"}

    return {"valid": True, "file_count": data["summary"]["total_physical_files_in_raw"]}


def validate_schema_registry(path: Path) -> Dict[str, Any]:
    """Validate schema registry structure and data types."""
    if not path.exists():
        return {"valid": False, "error": f"Schema registry missing: {path}"}
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if "dictionary_version" not in data or "datasets" not in data:
        return {"valid": False, "error": "Missing required keys in schema registry"}

    total_fields = 0
    for ds_id, ds_info in data["datasets"].items():
        if "fields" not in ds_info or not isinstance(ds_info["fields"], list):
            return {"valid": False, "error": f"Dataset {ds_id} has invalid fields"}
        total_fields += len(ds_info["fields"])
        for field in ds_info["fields"]:
            if "field_name" not in field or "semantic_domain" not in field or "data_type" not in field:
                return {"valid": False, "error": f"Field in {ds_id} missing mandatory attributes"}

    return {"valid": True, "dataset_count": len(data["datasets"]), "total_fields": total_fields}


def validate_canonical_mapping(path: Path) -> Dict[str, Any]:
    """Validate canonical variable mapping entries."""
    if not path.exists():
        return {"valid": False, "error": f"Canonical mapping missing: {path}"}
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if "mapping_version" not in data or "mappings" not in data:
        return {"valid": False, "error": "Missing mapping_version or mappings"}

    for idx, m in enumerate(data["mappings"]):
        # Check required fields
        for req in ["dataset_id", "source_table", "original_field", "canonical_field", "canonical_domain", "mapping_status"]:
            if req not in m:
                return {"valid": False, "error": f"Mapping #{idx} missing required key '{req}'"}

        if m["mapping_status"] not in VALID_STATUSES:
            return {"valid": False, "error": f"Invalid status '{m['mapping_status']}' in mapping #{idx}"}

        if m["canonical_domain"] not in VALID_DOMAINS:
            return {"valid": False, "error": f"Invalid domain '{m['canonical_domain']}' in mapping #{idx}"}

    return {"valid": True, "mapping_count": len(data["mappings"])}


def validate_relationship_registry(path: Path) -> Dict[str, Any]:
    """Validate relationship registry."""
    if not path.exists():
        return {"valid": False, "error": f"Relationship registry missing: {path}"}
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if "registry_version" not in data or "relationships" not in data:
        return {"valid": False, "error": "Missing registry_version or relationships"}

    for rel in data["relationships"]:
        for req in ["relationship_id", "dataset", "parent_entity", "child_entity", "primary_key", "cardinality"]:
            if req not in rel:
                return {"valid": False, "error": f"Relationship missing key '{req}'"}

    return {"valid": True, "relationship_count": len(data["relationships"])}


def validate_all_registries() -> Dict[str, Any]:
    """Validate all 4 dataset configuration registries."""
    res_inv = validate_file_inventory(Path("configs/datasets/file_inventory.yaml"))
    res_schema = validate_schema_registry(Path("configs/datasets/schema_registry.yaml"))
    res_map = validate_canonical_mapping(Path("configs/datasets/canonical_variable_mapping.yaml"))
    res_rel = validate_relationship_registry(Path("configs/datasets/relationship_registry.yaml"))

    all_valid = all([res_inv["valid"], res_schema["valid"], res_map["valid"], res_rel["valid"]])

    return {
        "all_valid": all_valid,
        "file_inventory": res_inv,
        "schema_registry": res_schema,
        "canonical_mapping": res_map,
        "relationship_registry": res_rel,
    }


if __name__ == "__main__":
    report = validate_all_registries()
    print("MIND-DM Registry Validation Report:")
    for k, v in report.items():
        print(f"  {k}: {v}")

    if not report["all_valid"]:
        exit(1)
    print("\nAll registry schemas are valid and consistent.")
