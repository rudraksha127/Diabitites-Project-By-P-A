#!/usr/bin/env python3
"""MIND-DM Sovereign Cloud Backup CLI Tool (V2-P47).

Creates an encrypted snapshot archive of tenant clinical state, medication ledgers,
and chained audit blocks for Zoho Sovereign Cloud (Chennai & Mumbai).
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure root directory and src are on sys.path
root_dir = Path(__file__).resolve().parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))
if str(root_dir / "src") not in sys.path:
    sys.path.insert(0, str(root_dir / "src"))

from mind_dm.security.disaster_recovery import disaster_recovery_service
from mind_dm.security.models import Permission, UserRole, UserSecurityContext

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("mind_dm.ops.backup")


def create_backup_snapshot(
    tenant_id: str = "tenant-apollo-mumbai",
    tag: str = "manual",
    output_dir: str = "data/backups",
) -> dict:
    """Create a verified sovereign backup snapshot and write to disk."""
    actor = UserSecurityContext(
        user_id="sre-operator-auto",
        email="sre@minddm.in",
        tenant_id=tenant_id,
        roles=[UserRole.ROLE_PLATFORM_OPERATOR],
        permissions={Permission.ADMIN_AUDIT, Permission.PRIVACY_MANAGE},
    )

    manifest = disaster_recovery_service.create_sovereign_backup(tenant_id=tenant_id, actor=actor)
    logger.info(f"Created backup snapshot: {manifest.backup_id} (tag: {tag})")
    logger.info(f"Records: {manifest.total_records} | Size: {manifest.payload_size_bytes} bytes")
    logger.info(f"SHA-256 Checksum: {manifest.sha256_checksum}")

    # Persist snapshot manifest and archive file
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    backup_file = out_path / f"{manifest.backup_id}_{tag}.archive.json"
    archive_data = {
        "backup_id": manifest.backup_id,
        "manifest": manifest.model_dump(),
        "payload_serialized": disaster_recovery_service._backups[manifest.backup_id][1],
        "tag": tag,
    }

    with open(backup_file, "w", encoding="utf-8") as f:
        json.dump(archive_data, f, indent=2)

    logger.info(f"Saved backup archive to: {backup_file}")
    return archive_data["manifest"]


def main() -> int:
    parser = argparse.ArgumentParser(description="MIND-DM Sovereign Cloud Backup Snapshot CLI")
    parser.add_argument("--tenant-id", default="tenant-apollo-mumbai", help="Target tenant ID")
    parser.add_argument("--tag", default="snapshot", help="Human-readable label/tag")
    parser.add_argument("--output-dir", default="data/backups", help="Target directory for backup manifests")

    args = parser.parse_args()

    try:
        manifest = create_backup_snapshot(
            tenant_id=args.tenant_id,
            tag=args.tag,
            output_dir=args.output_dir,
        )
        print(json.dumps(manifest, indent=2))
        return 0
    except Exception as exc:
        logger.error(f"Backup creation failed: {exc}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
