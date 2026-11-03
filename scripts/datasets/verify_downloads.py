"""MIND-DM: Download Integrity & File Structure Verification Utility.

Re-computes cryptographic checksums, verifies archive readability, inspects file
encodings and headers, and reports corruption without modifying data.
"""

import argparse
import csv
import hashlib
import json
import logging
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

# Ensure src is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

try:
    from mind_dm.data_platform.provenance import compute_file_sha256
except ImportError:
    def compute_file_sha256(filepath: Path) -> str:
        h = hashlib.sha256()
        with open(filepath, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.verify")


def verify_file_integrity(file_path: Path, expected_sha256: Optional[str] = None) -> Dict[str, Any]:
    """Verify that a local file exists, is non-empty, and matches its expected SHA-256."""
    if not file_path.exists():
        return {
            "file": str(file_path),
            "exists": False,
            "error": "FILE_NOT_FOUND",
            "verified": False,
        }

    size_bytes = file_path.stat().st_size
    if size_bytes == 0:
        return {
            "file": str(file_path),
            "exists": True,
            "size_bytes": 0,
            "error": "EMPTY_FILE",
            "verified": False,
        }

    actual_sha256 = compute_file_sha256(file_path)
    hash_matched = True
    if expected_sha256 and actual_sha256.lower() != expected_sha256.lower():
        hash_matched = False

    return {
        "file": str(file_path),
        "exists": True,
        "size_bytes": size_bytes,
        "sha256": actual_sha256,
        "hash_matched": hash_matched,
        "verified": hash_matched,
    }


def inspect_tabular_file(csv_path: Path, max_sample_rows: int = 5) -> Dict[str, Any]:
    """Verify basic readability, encoding, and header structure of a CSV or TSV file."""
    try:
        sample_lines = []
        with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
            for _ in range(max_sample_rows + 1):
                line = f.readline()
                if not line:
                    break
                sample_lines.append(line)

        if not sample_lines or not sample_lines[0].strip():
            return {"file": str(csv_path), "readable": False, "error": "EMPTY_OR_NO_HEADER"}

        # Attempt dialect detection
        delimiter = ","
        first_line = sample_lines[0]
        if "\t" in first_line and "," not in first_line:
            delimiter = "\t"
        elif ";" in first_line and "," not in first_line:
            delimiter = ";"

        reader = csv.reader(sample_lines, delimiter=delimiter)
        header = next(reader, [])
        sample_rows = list(reader)

        return {
            "file": str(csv_path),
            "readable": True,
            "delimiter": delimiter,
            "column_count": len(header),
            "columns": header[:20],  # First 20 columns
            "sample_row_count": len(sample_rows),
        }
    except Exception as e:
        return {"file": str(csv_path), "readable": False, "error": str(e)}


def inspect_archive_contents(zip_path: Path) -> Dict[str, Any]:
    """Verify ZIP archive integrity and inspect members without extraction."""
    if not zipfile.is_zipfile(zip_path):
        return {"archive": str(zip_path), "valid_zip": False, "error": "NOT_A_VALID_ZIP"}

    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            corrupted = zf.testzip()
            if corrupted:
                return {
                    "archive": str(zip_path),
                    "valid_zip": False,
                    "error": f"CORRUPTED_MEMBER_{corrupted}",
                }

            file_list: List[Dict[str, Any]] = []
            total_uncompressed = 0
            for info in zf.infolist():
                if not info.is_dir():
                    file_list.append({
                        "filename": info.filename,
                        "file_size": info.file_size,
                        "compress_size": info.compress_size,
                    })
                    total_uncompressed += info.file_size

            return {
                "archive": str(zip_path),
                "valid_zip": True,
                "file_count": len(file_list),
                "total_uncompressed_bytes": total_uncompressed,
                "members_sample": [f["filename"] for f in file_list[:15]],
            }
    except Exception as e:
        return {"archive": str(zip_path), "valid_zip": False, "error": str(e)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MIND-DM Download Verification Utility")
    parser.add_argument("--file", type=str, required=True, help="Path to file or archive to inspect")
    parser.add_argument("--expected-sha256", type=str, default=None, help="Expected SHA-256")
    args = parser.parse_args()

    p = Path(args.file)
    integ = verify_file_integrity(p, args.expected_sha256)
    print("File Integrity:", json.dumps(integ, indent=2))

    if p.suffix.lower() == ".zip":
        arch = inspect_archive_contents(p)
        print("Archive Inspection:", json.dumps(arch, indent=2))
    elif p.suffix.lower() in [".csv", ".tsv", ".txt"]:
        tab = inspect_tabular_file(p)
        print("Tabular Inspection:", json.dumps(tab, indent=2))

