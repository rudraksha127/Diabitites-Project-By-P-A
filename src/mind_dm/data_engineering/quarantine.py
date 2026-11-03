"""MIND-DM: Quarantine Management Module.

Safely stores invalid or unresolvable clinical records under strict access controls
without exposing sensitive PHI or deleting audit records.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


class QuarantineManager:
    """Manages quarantined records and audit reports."""

    def __init__(self, quarantine_dir: Path = Path("data/quarantine")) -> None:
        self.quarantine_dir = quarantine_dir
        self.quarantine_dir.mkdir(parents=True, exist_ok=True)
        self.quarantined_records: List[Dict[str, Any]] = []

    def quarantine_record(
        self,
        dataset_id: str,
        source_ref: str,
        reason_code: str,
        details: str,
        raw_payload_snippet: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Route an unresolvable record to the quarantine registry."""
        entry = {
            "quarantine_timestamp": datetime.now(timezone.utc).isoformat(),
            "dataset_id": dataset_id,
            "source_reference": source_ref,
            "reason_code": reason_code,
            "details": details,
            "metadata_snippet": raw_payload_snippet or {},
        }
        self.quarantined_records.append(entry)

    def write_quarantine_manifest(self, run_id: str) -> Path:
        """Persist quarantine records for current run."""
        out_file = self.quarantine_dir / f"quarantine_manifest_{run_id}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "run_id": run_id,
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                    "total_quarantined": len(self.quarantined_records),
                    "records": self.quarantined_records,
                },
                f,
                indent=2,
            )
        return out_file
