"""Unit tests for MIND-DM dataset integrity, archive auditing, and manifest validation."""

import gzip
import tarfile
import zipfile
from pathlib import Path
import pytest
import yaml

from scripts.datasets.inspect_archives import inspect_archive, inspect_tar, inspect_zip
from scripts.datasets.verify_downloads import (
    inspect_archive_contents,
    inspect_tabular_file,
    verify_file_integrity,
)


@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    return tmp_path


def test_verify_file_integrity_valid(temp_dir: Path):
    sample = temp_dir / "valid_sample.csv"
    content = b"header1,header2\nval1,val2\n"
    sample.write_bytes(content)

    import hashlib
    expected_sha256 = hashlib.sha256(content).hexdigest()

    res = verify_file_integrity(sample, expected_sha256=expected_sha256)
    assert res["exists"] is True
    assert res["verified"] is True
    assert res["hash_matched"] is True
    assert res["size_bytes"] == len(content)


def test_verify_file_integrity_mismatch(temp_dir: Path):
    sample = temp_dir / "mismatch_sample.csv"
    sample.write_bytes(b"content_a")

    res = verify_file_integrity(sample, expected_sha256="wrong_checksum_0000000000000000")
    assert res["exists"] is True
    assert res["verified"] is False
    assert res["hash_matched"] is False


def test_verify_file_integrity_missing_and_empty(temp_dir: Path):
    missing = temp_dir / "does_not_exist.csv"
    res_missing = verify_file_integrity(missing)
    assert res_missing["exists"] is False
    assert res_missing["verified"] is False

    empty = temp_dir / "empty.csv"
    empty.touch()
    res_empty = verify_file_integrity(empty)
    assert res_empty["exists"] is True
    assert res_empty["error"] == "EMPTY_FILE"
    assert res_empty["verified"] is False


def test_inspect_tabular_file(temp_dir: Path):
    csv_file = temp_dir / "test.csv"
    csv_file.write_text("patient_id,glucose,meal\nP001,135,breakfast\nP002,98,none\n", encoding="utf-8")

    tab = inspect_tabular_file(csv_file)
    assert tab["readable"] is True
    assert tab["delimiter"] == ","
    assert tab["column_count"] == 3
    assert tab["columns"] == ["patient_id", "glucose", "meal"]
    assert tab["sample_row_count"] == 2

    # Test TSV delimiter detection
    tsv_file = temp_dir / "test.tsv"
    tsv_file.write_text("time\treading\tunit\n00:00\t110\tmg/dL\n", encoding="utf-8")
    tab_tsv = inspect_tabular_file(tsv_file)
    assert tab_tsv["readable"] is True
    assert tab_tsv["delimiter"] == "\t"
    assert tab_tsv["column_count"] == 3


def test_inspect_archive_zip(temp_dir: Path):
    zip_path = temp_dir / "archive.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("test1.csv", "a,b\n1,2\n")
        zf.writestr("sub/test2.csv", "c,d\n3,4\n")

    res = inspect_archive(zip_path)
    assert res["is_valid"] is True
    assert res["format"] == "zip"
    assert res["file_count"] == 2
    assert res["safe_from_traversal"] is True
    assert len(res["suspicious_files"]) == 0


def test_inspect_archive_corrupted(temp_dir: Path):
    corrupt_path = temp_dir / "corrupted.zip"
    corrupt_path.write_bytes(b"PK\x03\x04ThisIsNotAValidZipArchiveHeader")

    res = inspect_archive(corrupt_path)
    assert res["is_valid"] is False


def test_inspect_archive_tar(temp_dir: Path):
    tar_path = temp_dir / "archive.tar"
    with tarfile.open(tar_path, "w") as tf:
        subfile = temp_dir / "inside.txt"
        subfile.write_text("hello inside tar")
        tf.add(subfile, arcname="inside.txt")

    res = inspect_archive(tar_path)
    assert res["is_valid"] is True
    assert res["format"] == "tar"
    assert res["file_count"] == 1
    assert res["safe_from_traversal"] is True


def test_acquisition_manifest_yaml_validity():
    manifest_path = Path("configs/datasets/acquisition_manifest.yaml")
    assert manifest_path.exists(), "Manifest file must exist"

    with open(manifest_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    assert "manifest_version" in data
    assert "acquisitions" in data
    assert "shanghai_datasets_bundle" in data["acquisitions"]
    assert "uci_diabetes_130_hospitals" in data["acquisitions"]

    shanghai = data["acquisitions"]["shanghai_datasets_bundle"]
    assert shanghai["category"] == "CATEGORY_A_PUBLIC"
    assert shanghai["archive"]["status"] == "VERIFIED"
    assert shanghai["archive"]["size_bytes"] > 0
    assert len(shanghai["archive"]["sha256"]) == 64

    uci = data["acquisitions"]["uci_diabetes_130_hospitals"]
    assert uci["category"] == "CATEGORY_A_PUBLIC"
    assert uci["archive"]["status"] == "VERIFIED"
    assert uci["archive"]["size_bytes"] > 0
    assert len(uci["archive"]["sha256"]) == 64


def test_acquisition_status_yaml_validity():
    status_path = Path("configs/datasets/acquisition_status.yaml")
    assert status_path.exists(), "Status file must exist"

    with open(status_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    assert "summary" in data
    assert data["summary"]["total_candidates"] == 9
    assert data["summary"]["acquired_and_verified"] >= 3
    assert "status_entries" in data

    entries = data["status_entries"]
    assert entries["shanghai_t1dm"]["status"] == "ACQUISITION_COMPLETED"
    assert entries["shanghai_t2dm"]["status"] == "ACQUISITION_COMPLETED"
    assert entries["uci_130_us_hospitals"]["status"] == "ACQUISITION_COMPLETED"
    assert entries["diatrend"]["status"] == "ACCESS_BLOCKED_CREDENTIAL_REQUIRED"
    assert entries["mimic_iv"]["status"] == "ACCESS_BLOCKED_CREDENTIAL_REQUIRED"
    assert entries["sidiap"]["status"] == "ACCESS_BLOCKED_INSTITUTIONAL_APPROVAL_REQUIRED"
    assert entries["diamond_trial"]["status"] == "ACCESS_BLOCKED_INSTITUTIONAL_APPROVAL_REQUIRED"
