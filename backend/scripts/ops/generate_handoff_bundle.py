#!/usr/bin/env python3
"""MIND-DM Portable Final Handoff Bundle Generator (V2-P48).

Packages the complete product and research release into a portable, self-contained ZIP
archive excluding transient build artifacts, virtual environments, and node_modules.
Emits SHA-256 cryptographic checksum for independent auditability.
"""

from __future__ import annotations

import hashlib
import logging
import os
import sys
import zipfile
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("mind_dm.ops.handoff_bundle")

EXCLUDED_DIR_NAMES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    "coverage",
    "htmlcov",
    ".vite",
    "test-results",
}

EXCLUDED_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".pyd",
    ".DS_Store",
    ".tmp",
    ".log",
    ".zip",
}


def should_include_file(path: Path) -> bool:
    """Determine whether a file should be included in the handoff archive."""
    for part in path.parts:
        if part in EXCLUDED_DIR_NAMES:
            return False
    if path.suffix in EXCLUDED_EXTENSIONS:
        return False
    return True


def create_handoff_bundle(
    root_dir: str = ".",
    output_zip: str = "dist/MIND_DM_V2_FINAL_HANDOFF_BUNDLE.zip",
) -> tuple[str, str, int]:
    """Package the repository into a portable release ZIP and return path, SHA-256, and file count."""
    root_path = Path(root_dir).resolve()
    out_path = Path(output_zip).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    included_count = 0
    logger.info(f"Assembling portable handoff bundle from {root_path}...")

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for foldername, subfolders, filenames in os.walk(root_path):
            current_folder = Path(foldername)
            # Prune excluded directories in-place
            subfolders[:] = [d for d in subfolders if d not in EXCLUDED_DIR_NAMES]

            for filename in filenames:
                file_path = current_folder / filename
                if should_include_file(file_path) and file_path != out_path:
                    arcname = file_path.relative_to(root_path)
                    zip_file.write(file_path, arcname)
                    included_count += 1

    # Compute SHA-256 checksum of generated ZIP
    hasher = hashlib.sha256()
    with open(out_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    checksum = hasher.hexdigest()

    file_size_mb = out_path.stat().st_size / (1024 * 1024)
    logger.info(f"Handoff bundle created: {out_path}")
    logger.info(f"Included Files: {included_count} | Archive Size: {file_size_mb:.2f} MB")
    logger.info(f"SHA-256 Checksum: {checksum}")

    return str(out_path), checksum, included_count


def main() -> int:
    try:
        bundle_path, checksum, count = create_handoff_bundle()
        print(f"BUNDLE_PATH={bundle_path}")
        print(f"SHA256={checksum}")
        print(f"FILE_COUNT={count}")
        return 0
    except Exception as exc:
        logger.error(f"Bundle generation failed: {exc}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
