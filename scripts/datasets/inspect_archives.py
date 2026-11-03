"""MIND-DM: Archive Inspection & Security Audit Utility.

Inspects archive contents (ZIP, TAR, GZ) without full extraction, auditing
member paths for directory traversal vulnerabilities (ZipSlip), checking
compression ratios, detecting suspicious executable extensions, and generating
structural inventories.
"""

import argparse
import json
import logging
import os
import sys
import tarfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.inspect_archive")

FORBIDDEN_EXTENSIONS = {".exe", ".bat", ".cmd", ".vbs", ".sh", ".ps1", ".com", ".scr", ".pif"}


def inspect_zip(archive_path: Path) -> Dict[str, Any]:
    """Inspect a ZIP archive and evaluate safety constraints."""
    if not zipfile.is_zipfile(archive_path):
        return {
            "archive": str(archive_path),
            "format": "zip",
            "is_valid": False,
            "error": "Not a valid ZIP archive",
        }

    members: List[Dict[str, Any]] = []
    total_uncompressed = 0
    total_compressed = 0
    traversal_warnings: List[str] = []
    suspicious_files: List[str] = []

    try:
        with zipfile.ZipFile(archive_path, "r") as zf:
            corrupted = zf.testzip()
            if corrupted:
                return {
                    "archive": str(archive_path),
                    "format": "zip",
                    "is_valid": False,
                    "error": f"CRC check failed on member: {corrupted}",
                }

            for info in zf.infolist():
                name = info.filename
                # Path traversal check
                if ".." in name or name.startswith("/") or name.startswith("\\"):
                    traversal_warnings.append(name)

                # Suspicious extension check
                ext = Path(name).suffix.lower()
                if ext in FORBIDDEN_EXTENSIONS:
                    suspicious_files.append(name)

                if not info.is_dir():
                    members.append({
                        "name": name,
                        "size_uncompressed": info.file_size,
                        "size_compressed": info.compress_size,
                    })
                    total_uncompressed += info.file_size
                    total_compressed += info.compress_size

        compression_ratio = (
            round(total_uncompressed / max(total_compressed, 1), 2)
            if total_compressed > 0
            else 1.0
        )

        return {
            "archive": str(archive_path),
            "format": "zip",
            "is_valid": True,
            "file_count": len(members),
            "total_uncompressed_bytes": total_uncompressed,
            "total_compressed_bytes": total_compressed,
            "compression_ratio": compression_ratio,
            "safe_from_traversal": len(traversal_warnings) == 0,
            "traversal_warnings": traversal_warnings,
            "suspicious_files": suspicious_files,
            "members": members[:30],  # preview top 30
        }
    except Exception as e:
        return {
            "archive": str(archive_path),
            "format": "zip",
            "is_valid": False,
            "error": str(e),
        }


def inspect_tar(archive_path: Path) -> Dict[str, Any]:
    """Inspect a TAR archive (tar, tar.gz, tgz, tar.bz2) and evaluate safety constraints."""
    if not tarfile.is_tarfile(archive_path):
        return {
            "archive": str(archive_path),
            "format": "tar",
            "is_valid": False,
            "error": "Not a valid TAR archive",
        }

    members: List[Dict[str, Any]] = []
    total_uncompressed = 0
    traversal_warnings: List[str] = []
    suspicious_files: List[str] = []

    try:
        with tarfile.open(archive_path, "r:*") as tf:
            for member in tf.getmembers():
                name = member.name
                if ".." in name or name.startswith("/") or name.startswith("\\"):
                    traversal_warnings.append(name)

                ext = Path(name).suffix.lower()
                if ext in FORBIDDEN_EXTENSIONS:
                    suspicious_files.append(name)

                if member.isfile():
                    members.append({
                        "name": name,
                        "size_uncompressed": member.size,
                    })
                    total_uncompressed += member.size

        return {
            "archive": str(archive_path),
            "format": "tar",
            "is_valid": True,
            "file_count": len(members),
            "total_uncompressed_bytes": total_uncompressed,
            "safe_from_traversal": len(traversal_warnings) == 0,
            "traversal_warnings": traversal_warnings,
            "suspicious_files": suspicious_files,
            "members": members[:30],
        }
    except Exception as e:
        return {
            "archive": str(archive_path),
            "format": "tar",
            "is_valid": False,
            "error": str(e),
        }


def inspect_archive(archive_path: Path) -> Dict[str, Any]:
    """Dispatch archive inspection based on suffix."""
    suffix = archive_path.suffix.lower()
    if suffix == ".zip":
        return inspect_zip(archive_path)
    elif suffix in [".tar", ".gz", ".tgz", ".bz2"]:
        return inspect_tar(archive_path)
    else:
        # Try zip first, then tar
        if zipfile.is_zipfile(archive_path):
            return inspect_zip(archive_path)
        elif tarfile.is_tarfile(archive_path):
            return inspect_tar(archive_path)
        return {
            "archive": str(archive_path),
            "is_valid": False,
            "error": f"Unsupported or unrecognizable archive format: {archive_path.name}",
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MIND-DM Archive Inspection Utility")
    parser.add_argument("--archive", type=str, required=True, help="Path to archive")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    args = parser.parse_args()

    res = inspect_archive(Path(args.archive))
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"Archive: {res.get('archive')}")
        print(f"Format: {res.get('format')}")
        print(f"Valid: {res.get('is_valid')}")
        if res.get("is_valid"):
            print(f"Files: {res.get('file_count')}")
            print(f"Total Uncompressed: {res.get('total_uncompressed_bytes')} bytes")
            print(f"Safe from Traversal: {res.get('safe_from_traversal')}")
            print(f"Suspicious files detected: {len(res.get('suspicious_files', []))}")
            if res.get("traversal_warnings"):
                print(f"WARNING: Traversal paths detected: {res.get('traversal_warnings')}")
            if res.get("suspicious_files"):
                print(f"WARNING: Suspicious files: {res.get('suspicious_files')}")
        else:
            print(f"Error: {res.get('error')}")
