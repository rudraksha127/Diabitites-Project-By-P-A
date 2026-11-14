"""Clinician feedback and disposition capture subpackage for Objective 05."""

from typing import Dict, Optional
from datetime import datetime, timezone


def record_clinician_feedback_audit(
    review_id: str,
    clinician_uhid: str,
    action: str,
    rationale: Optional[str] = None
) -> Dict[str, str]:
    """Structure clinician feedback and override audit records."""
    return {
        "review_id": review_id,
        "clinician_uhid": clinician_uhid,
        "action": action,
        "rationale": rationale or "No additional commentary provided.",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "audit_policy": "HUMAN_IN_THE_LOOP_ENFORCED"
    }
