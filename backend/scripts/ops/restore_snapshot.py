#!/usr/bin/env python3
"""MIND-DM Sovereign Cloud Restore CLI Tool (V2-P47).

Restores and verifies clinical state and audit chains from an encrypted backup snapshot.
Enforces RTO < 15 minutes and RPO < 5 minutes verification.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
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
logger = logging.getLogger("mind_dm.ops.restore")


def restore_backup_snapshot(
    backup_id: str,
    tenant_id: str = "tenant-apollo-mumbai",
) -> dict:
    """Execute automated restore drill and return verification report."""
    actor = UserSecurityContext(
        user_id="sre-restore-auto",
        email="sre@minddm.in",
        tenant_id=tenant_id,
        roles=[UserRole.ROLE_PLATFORM_OPERATOR],
        permissions={Permission.ADMIN_AUDIT, Permission.PRIVACY_MANAGE},
    )

    logger.info(f"Initiating sovereign restore verification drill for backup: {backup_id}")
    report = disaster_recovery_service.execute_restore_drill(backup_id=backup_id, actor=actor)

    logger.info(f"Restore drill ID: {report.drill_id}")
    logger.info(f"Integrity verified: {report.integrity_verified}")
    logger.info(f"RTO: {report.rto_seconds:.4f}s (SLA Met: {report.rto_sla_met})")
    logger.info(f"RPO: {report.rpo_seconds:.4f}s (SLA Met: {report.rpo_sla_met})")

    if not report.integrity_verified or not report.rto_sla_met or not report.rpo_sla_met:
        raise RuntimeError("Disaster recovery restore drill failed SLA or integrity verification!")

    return report.model_dump()


def main() -> int:
    parser = argparse.ArgumentParser(description="MIND-DM Sovereign Cloud Restore CLI")
    parser.add_argument("--backup-id", required=True, help="Backup snapshot ID to restore")
    parser.add_argument("--tenant-id", default="tenant-apollo-mumbai", help="Target tenant ID")

    args = parser.parse_args()

    try:
        report = restore_backup_snapshot(backup_id=args.backup_id, tenant_id=args.tenant_id)
        print(json.dumps(report, indent=2))
        return 0
    except Exception as exc:
        logger.error(f"Restore verification failed: {exc}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
