"""MIND-DM: Censoring & Follow-Up Policy Handler.

Evaluates right-censoring boundaries and competing risk events across prospective horizons.
"""

from typing import Any, Dict, List, Optional
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class CensoringHandler:
    """Evaluates observation truncation and competing risks."""

    @staticmethod
    def evaluate_cgm_right_censoring(
        sensor_max_time: pd.Timestamp,
        required_horizon_time: pd.Timestamp,
    ) -> Dict[str, Any]:
        """Check whether sensor telemetry terminates before target horizon."""
        if sensor_max_time < required_horizon_time:
            truncated_minutes = (required_horizon_time - sensor_max_time).total_seconds() / 60.0
            return {
                "is_censored": True,
                "label_status": LabelStatus.CENSORED.value,
                "truncated_minutes": truncated_minutes,
                "reason": "Sensor session terminated prior to evaluation horizon.",
            }

        return {
            "is_censored": False,
            "label_status": LabelStatus.VALID_NEGATIVE.value,
            "truncated_minutes": 0.0,
            "reason": None,
        }

    @staticmethod
    def evaluate_inpatient_competing_risks(
        discharge_disposition_id: int,
        competing_risk_codes: List[int] = [11, 13, 14, 19, 20, 21],
    ) -> Dict[str, Any]:
        """Check for in-hospital mortality or hospice discharge acting as competing risks."""
        if discharge_disposition_id in competing_risk_codes:
            return {
                "has_competing_risk": True,
                "is_eligible": False,
                "label_status": LabelStatus.CENSORED.value,
                "reason": f"Competing risk: Discharge disposition code {discharge_disposition_id} (Mortality / Hospice).",
            }

        return {
            "has_competing_risk": False,
            "is_eligible": True,
            "label_status": LabelStatus.VALID_NEGATIVE.value,
            "reason": None,
        }
