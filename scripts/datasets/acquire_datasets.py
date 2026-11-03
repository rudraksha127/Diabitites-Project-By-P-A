"""MIND-DM: Reusable Dataset Acquisition & Safe Ingestion Utility.

Supports streaming HTTP downloads, retry with exponential backoff, checksum verification,
ZipSlip path-traversal protection, and immutable raw data preservation.
"""

import argparse
import hashlib
import json
import logging
import os
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import requests

# Configure logging
LOG_DIR = Path("data/acquisition_logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "acquisition.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("mind_dm.acquisition")


def compute_hash(filepath: Path, algorithm: str = "sha256", chunk_size: int = 65536) -> str:
    """Compute cryptographic hash of a file using streaming chunks."""
    h = hashlib.new(algorithm.lower())
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def safe_extract_zip(zip_path: Path, extract_dir: Path) -> List[str]:
    """Extract a ZIP archive with strict ZipSlip path-traversal protection.

    Args:
        zip_path: Path to the ZIP archive.
        extract_dir: Destination directory for extracted contents.

    Returns:
        List of relative paths of extracted files.

    Raises:
        ValueError: If an unsafe path traversal attempt is detected.
    """
    extract_dir = extract_dir.resolve()
    extract_dir.mkdir(parents=True, exist_ok=True)
    extracted_files: List[str] = []

    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            # Resolve target path
            member_path = (extract_dir / member.filename).resolve()

            # Security Invariant: Path must be strictly within extract_dir
            if not str(member_path).startswith(str(extract_dir)):
                raise ValueError(
                    f"Security Error: Path traversal attempt detected in archive member: '{member.filename}'"
                )

            # Prevent extracting unsafe executable extensions
            forbidden_exts = {".exe", ".bat", ".cmd", ".vbs", ".sh", ".ps1"}
            if Path(member.filename).suffix.lower() in forbidden_exts:
                raise ValueError(
                    f"Security Error: Disallowed executable file in archive: '{member.filename}'"
                )

            zf.extract(member, extract_dir)
            if not member.is_dir():
                rel_path = str(member_path.relative_to(extract_dir)).replace("\\", "/")
                extracted_files.append(rel_path)

    logger.info(f"Safely extracted {len(extracted_files)} files to {extract_dir}")
    return extracted_files


def download_file(
    url: str,
    target_path: Path,
    expected_hash: Optional[str] = None,
    hash_algorithm: str = "sha256",
    max_retries: int = 3,
    timeout: int = 30,
    chunk_size: int = 65536,
) -> Dict[str, Any]:
    """Download a file via streaming HTTP with retry, resuming, and integrity checks.

    Args:
        url: Remote HTTP(S) download URL.
        target_path: Local destination file path.
        expected_hash: Expected hex digest of the downloaded file.
        hash_algorithm: Hash algorithm name ('sha256' or 'md5').
        max_retries: Maximum download retry attempts.
        timeout: Network socket timeout in seconds.
        chunk_size: Streaming chunk size in bytes.

    Returns:
        Dictionary containing download metadata, size, hashes, and status.
    """
    target_path.parent.mkdir(parents=True, exist_ok=True)

    # Check for duplicate download
    if target_path.exists() and target_path.stat().st_size > 0:
        actual_hash = compute_hash(target_path, hash_algorithm)
        if expected_hash and actual_hash.lower() == expected_hash.lower():
            logger.info(f"Target already exists with matching checksum: {target_path}")
            return {
                "status": "ALREADY_EXISTS",
                "target_path": str(target_path),
                "size_bytes": target_path.stat().st_size,
                "hash": actual_hash,
                "verified": True,
            }

    temp_path = target_path.with_suffix(target_path.suffix + ".part")
    attempt = 0
    start_time = datetime.now(timezone.utc).isoformat()

    while attempt < max_retries:
        attempt += 1
        try:
            logger.info(f"Download attempt {attempt}/{max_retries}: {url} -> {target_path.name}")
            headers = {"User-Agent": "MIND-DM-Research-Client/1.0"}
            response = requests.get(url, stream=True, timeout=timeout, headers=headers)
            response.raise_for_status()

            total_bytes = 0
            with open(temp_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        total_bytes += len(chunk)

            # Atomic rename on complete download
            if target_path.exists():
                target_path.unlink()
            temp_path.rename(target_path)

            # Compute verification checksums
            actual_sha256 = compute_hash(target_path, "sha256")
            actual_md5 = compute_hash(target_path, "md5")

            verified = True
            if expected_hash:
                test_hash = actual_sha256 if hash_algorithm == "sha256" else actual_md5
                if test_hash.lower() != expected_hash.lower():
                    verified = False
                    logger.error(
                        f"Checksum mismatch for {target_path.name}! Expected: {expected_hash}, Got: {test_hash}"
                    )
                    raise ValueError(f"Checksum mismatch for {target_path.name}")

            logger.info(f"Successfully acquired {target_path.name} ({total_bytes} bytes).")
            return {
                "status": "DOWNLOAD_COMPLETED",
                "target_path": str(target_path),
                "size_bytes": total_bytes,
                "sha256": actual_sha256,
                "md5": actual_md5,
                "verified": verified,
                "start_time": start_time,
                "end_time": datetime.now(timezone.utc).isoformat(),
            }

        except Exception as e:
            logger.warning(f"Download error on attempt {attempt}: {e}")
            if temp_path.exists():
                temp_path.unlink()
            if attempt >= max_retries:
                logger.error(f"Failed to acquire {url} after {max_retries} attempts.")
                return {
                    "status": "DOWNLOAD_FAILED",
                    "error": str(e),
                    "target_path": str(target_path),
                    "verified": False,
                }
            time.sleep(2 ** attempt)  # Exponential backoff


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MIND-DM Dataset Acquisition Utility")
    parser.add_argument("--url", type=str, required=True, help="Download URL")
    parser.add_argument("--target", type=str, required=True, help="Destination file path")
    parser.add_argument("--expected-hash", type=str, default=None, help="Expected hash")
    parser.add_argument("--algorithm", type=str, default="sha256", help="Hash algorithm (sha256/md5)")
    parser.add_argument("--extract-to", type=str, default=None, help="Optional directory to extract archive")
    args = parser.parse_args()

    res = download_file(
        url=args.url,
        target_path=Path(args.target),
        expected_hash=args.expected_hash,
        hash_algorithm=args.algorithm,
    )

    if res.get("verified", False) and args.extract_to:
        extract_dir = Path(args.extract_to)
        logger.info(f"Extracting archive to {extract_dir}...")
        extracted = safe_extract_zip(Path(args.target), extract_dir)
        res["extracted_file_count"] = len(extracted)
        res["extract_dir"] = str(extract_dir)

    print(json.dumps(res, indent=2))

