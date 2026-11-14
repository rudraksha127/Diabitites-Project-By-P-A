"""Unit tests for MIND-DM Dataset Provenance and Manifest Integrity."""

import tempfile
from pathlib import Path
from mind_dm.data_platform.provenance import (
    DatasetManifest,
    compute_file_sha256,
    generate_dataset_manifest,
    load_manifest_json,
    save_manifest_json,
    verify_manifest_integrity,
)


def test_sha256_computation():
    """Verify that file hashing produces correct SHA-256 digests."""
    with tempfile.NamedTemporaryFile("w+", delete=False) as f:
        f.write("MIND-DM-TEST-DATA")
        temp_path = Path(f.name)

    try:
        digest = compute_file_sha256(temp_path)
        assert isinstance(digest, str)
        assert len(digest) == 64
        # Hash of same file must be deterministic
        assert compute_file_sha256(temp_path) == digest
    finally:
        temp_path.unlink()


def test_manifest_generation_and_integrity_verification():
    """Verify manifest generation from a directory and subsequent integrity verification."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        base_dir = Path(tmp_dir)
        sub_dir = base_dir / "raw"
        sub_dir.mkdir(parents=True)
        file1 = sub_dir / "data1.csv"
        file1.write_text("col1,col2\n1,2\n3,4")

        manifest = generate_dataset_manifest(
            dataset_id="TEST_DATASET",
            source_name="Test Lab",
            citation_or_url="https://example.com/data",
            dataset_release="1.0",
            acquisition_date="2026-11-03",
            access_tier="Open Research",
            license_type="CC-BY-4.0",
            cohort_definition="Test Cohort",
            research_track="TRACK_A_CGM",
            dataset_dir=base_dir,
            contains_no_raw_phi=True,
        )

        assert manifest.dataset_id == "TEST_DATASET"
        assert len(manifest.file_inventory) >= 1
        assert manifest.contains_no_raw_phi is True

        # Verify integrity on intact files
        check = verify_manifest_integrity(manifest, base_dir)
        assert check["verified"] is True
        assert len(check["missing_files"]) == 0
        assert len(check["hash_mismatches"]) == 0

        # Save and reload manifest
        manifest_file = base_dir / "manifest.json"
        save_manifest_json(manifest, manifest_file)
        reloaded = load_manifest_json(manifest_file)
        assert reloaded.dataset_id == manifest.dataset_id

        # Tamper with file to ensure hash mismatch detection
        file1.write_text("TAMPERED_DATA")
        tamper_check = verify_manifest_integrity(manifest, base_dir)
        assert tamper_check["verified"] is False
        assert len(tamper_check["hash_mismatches"]) == 1
