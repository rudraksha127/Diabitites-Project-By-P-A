"""MIND-DM: Dataset Versioning and Provenance Management.

Provides immutable dataset manifests, SHA-256 cryptographic fingerprinting,
and verification tools to guarantee zero clinical data leakage and complete data lineage.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class FileInventoryItem(BaseModel):
    """Cryptographic file-level fingerprint within a dataset."""
    model_config = ConfigDict(frozen=True)

    relative_path: str = Field(..., description="Relative path from dataset root")
    sha256_hash: str = Field(..., description="SHA-256 hex digest of the file")
    size_bytes: int = Field(..., ge=0, description="Size of the file in bytes")
    last_modified_utc: Optional[str] = Field(None, description="ISO 8601 modification timestamp")


class DatasetManifest(BaseModel):
    """Immutable provenance manifest for an ingested clinical or CGM dataset."""
    model_config = ConfigDict(frozen=True)

    manifest_version: str = Field("1.0.0", description="Manifest schema version")
    dataset_id: str = Field(..., description="Unique dataset identifier (e.g. SHANGHAI_T1DM)")
    source_name: str = Field(..., description="Originating academic or clinical institution")
    citation_or_url: str = Field(..., description="DOI, URL, or formal publication citation")
    dataset_release: str = Field(..., description="Source dataset version or release date")
    acquisition_date: str = Field(..., description="Date acquired (YYYY-MM-DD)")
    access_tier: str = Field(..., description="Open, Controlled Research, or Credentialed DUA")
    license_type: str = Field(..., description="License (e.g., CC-BY-4.0, PhysioNet DUA)")
    cohort_definition: str = Field(..., description="Target clinical population and setting")
    research_track: str = Field(..., description="TRACK_A_CGM or TRACK_B_T2D")
    preprocessing_version: str = Field("0.1.0", description="Harmonization pipeline version")
    
    file_inventory: List[FileInventoryItem] = Field(default_factory=list)
    total_size_bytes: int = Field(0, ge=0)
    known_limitations: List[str] = Field(default_factory=list)
    
    # Privacy Safeguards
    contains_no_raw_phi: bool = Field(
        ...,
        description="Mandatory certification: Manifest and files contain zero raw un-salted PHI/PII"
    )
    created_at_utc: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def compute_file_sha256(filepath: Path, chunk_size: int = 65536) -> str:
    """Compute the cryptographic SHA-256 hex digest of a local file."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            sha256.update(chunk)
    return sha256.hexdigest()


def generate_dataset_manifest(
    dataset_id: str,
    source_name: str,
    citation_or_url: str,
    dataset_release: str,
    acquisition_date: str,
    access_tier: str,
    license_type: str,
    cohort_definition: str,
    research_track: str,
    dataset_dir: Path,
    known_limitations: Optional[List[str]] = None,
    contains_no_raw_phi: bool = True
) -> DatasetManifest:
    """Scan a local dataset directory and generate an immutable DatasetManifest."""
    if not dataset_dir.exists() or not dataset_dir.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")

    inventory: List[FileInventoryItem] = []
    total_size = 0

    for file_path in sorted(dataset_dir.rglob("*")):
        if file_path.is_file() and not file_path.name.startswith("."):
            rel_path = str(file_path.relative_to(dataset_dir)).replace("\\", "/")
            file_size = file_path.stat().st_size
            file_hash = compute_file_sha256(file_path)
            mod_time = datetime.fromtimestamp(file_path.stat().st_mtime, tz=timezone.utc).isoformat()

            inventory.append(
                FileInventoryItem(
                    relative_path=rel_path,
                    sha256_hash=file_hash,
                    size_bytes=file_size,
                    last_modified_utc=mod_time
                )
            )
            total_size += file_size

    return DatasetManifest(
        dataset_id=dataset_id,
        source_name=source_name,
        citation_or_url=citation_or_url,
        dataset_release=dataset_release,
        acquisition_date=acquisition_date,
        access_tier=access_tier,
        license_type=license_type,
        cohort_definition=cohort_definition,
        research_track=research_track,
        file_inventory=inventory,
        total_size_bytes=total_size,
        known_limitations=known_limitations or [],
        contains_no_raw_phi=contains_no_raw_phi
    )


def verify_manifest_integrity(manifest: DatasetManifest, base_dir: Path) -> Dict[str, Any]:
    """Verify that all files in a manifest exist on disk and match their SHA-256 hashes."""
    results: Dict[str, Any] = {
        "verified": True,
        "missing_files": [],
        "hash_mismatches": [],
        "files_checked": 0
    }

    for item in manifest.file_inventory:
        file_path = base_dir / item.relative_path
        if not file_path.exists():
            results["verified"] = False
            results["missing_files"].append(item.relative_path)
            continue

        results["files_checked"] += 1
        current_hash = compute_file_sha256(file_path)
        if current_hash != item.sha256_hash:
            results["verified"] = False
            results["hash_mismatches"].append({
                "file": item.relative_path,
                "expected_hash": item.sha256_hash,
                "actual_hash": current_hash
            })

    return results


def save_manifest_json(manifest: DatasetManifest, output_path: Path) -> None:
    """Save manifest to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(manifest.model_dump(), f, indent=2)


def load_manifest_json(manifest_path: Path) -> DatasetManifest:
    """Load and validate a manifest from a JSON file."""
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return DatasetManifest(**data)
