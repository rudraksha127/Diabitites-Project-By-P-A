"""Unit tests for MIND-DM dataset acquisition and safe ingestion tooling."""

import io
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

from scripts.datasets.acquire_datasets import (
    compute_hash,
    download_file,
    safe_extract_zip,
)


@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    return tmp_path


def test_compute_hash(temp_dir: Path):
    test_file = temp_dir / "sample.txt"
    test_file.write_bytes(b"MIND-DM Scientific Reproducibility Verification")
    
    sha256 = compute_hash(test_file, "sha256")
    md5 = compute_hash(test_file, "md5")
    
    assert isinstance(sha256, str)
    assert len(sha256) == 64
    assert isinstance(md5, str)
    assert len(md5) == 32


def test_safe_extract_zip_valid(temp_dir: Path):
    zip_path = temp_dir / "valid.zip"
    extract_dir = temp_dir / "extracted"

    # Create a valid test ZIP
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("data/patient_01.csv", "timestamp,glucose\n2026-01-01,120\n")
        zf.writestr("metadata.json", '{"cohort": "test"}')

    extracted = safe_extract_zip(zip_path, extract_dir)
    assert len(extracted) == 2
    assert (extract_dir / "data" / "patient_01.csv").exists()
    assert (extract_dir / "metadata.json").exists()


def test_safe_extract_zip_blocks_zipslip_traversal(temp_dir: Path):
    zip_path = temp_dir / "malicious_traversal.zip"
    extract_dir = temp_dir / "extracted"

    # Create a mock zip with ZipSlip path traversal
    with zipfile.ZipFile(zip_path, "w") as zf:
        # We manually construct ZipInfo with .. traversal
        info = zipfile.ZipInfo("../../evil_system_overwrite.txt")
        zf.writestr(info, "MALICIOUS CONTENT")

    with pytest.raises(ValueError, match="Path traversal attempt detected"):
        safe_extract_zip(zip_path, extract_dir)


def test_safe_extract_zip_blocks_forbidden_extensions(temp_dir: Path):
    zip_path = temp_dir / "malicious_executable.zip"
    extract_dir = temp_dir / "extracted"

    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("payload.exe", b"MZ\x90\x00")

    with pytest.raises(ValueError, match="Disallowed executable file"):
        safe_extract_zip(zip_path, extract_dir)


def test_download_file_success(temp_dir: Path):
    target_path = temp_dir / "downloaded.txt"
    mock_content = b"Simulated open-access clinical data payload"

    mock_resp = MagicMock()
    mock_resp.iter_content.return_value = [mock_content]
    mock_resp.raise_for_status.return_value = None

    with patch("requests.get", return_value=mock_resp):
        res = download_file(
            url="https://mock.research.org/data.txt",
            target_path=target_path,
        )

    assert res["status"] == "DOWNLOAD_COMPLETED"
    assert res["verified"] is True
    assert target_path.exists()
    assert target_path.read_bytes() == mock_content


def test_download_file_already_exists(temp_dir: Path):
    target_path = temp_dir / "existing.txt"
    content = b"Pre-existing verified clinical archive"
    target_path.write_bytes(content)
    
    import hashlib
    expected_hash = hashlib.sha256(content).hexdigest()

    with patch("requests.get") as mock_get:
        res = download_file(
            url="https://mock.research.org/existing.txt",
            target_path=target_path,
            expected_hash=expected_hash,
            hash_algorithm="sha256",
        )
        mock_get.assert_not_called()

    assert res["status"] == "ALREADY_EXISTS"
    assert res["verified"] is True


def test_download_file_retry_and_failure(temp_dir: Path):
    target_path = temp_dir / "failed.txt"

    with patch("requests.get", side_effect=Exception("Connection refused")):
        res = download_file(
            url="https://mock.research.org/failed.txt",
            target_path=target_path,
            max_retries=2,
            timeout=1,
        )

    assert res["status"] == "DOWNLOAD_FAILED"
    assert res["verified"] is False
    assert not target_path.exists()
