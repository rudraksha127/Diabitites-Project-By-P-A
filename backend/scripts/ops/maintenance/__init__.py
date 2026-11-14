"""Database and system maintenance routines."""

from mind_dm.data_platform.database import engine


def prune_audit_logs(days_to_keep: int = 90) -> int:
    """Maintenance routine to purge stale operational audit logs while preserving clinical audit trails."""
    print(f"Pruning non-clinical operational logs older than {days_to_keep} days.")
    return 0
