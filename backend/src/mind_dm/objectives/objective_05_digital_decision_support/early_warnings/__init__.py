"""Acute threshold early warnings subpackage for Objective 05."""

from typing import Dict, List


def evaluate_acute_glycemic_warnings(recent_cgm_values: list[float]) -> list[dict[str, str]]:
    """Flag immediate acute hypoglycemia (<70 mg/dL) or severe hyperglycemia (>250 mg/dL)."""
    alerts = []
    if not recent_cgm_values:
        return alerts
    latest = recent_cgm_values[-1]
    if latest < 54.0:
        alerts.append({"severity": "CRITICAL", "type": "URGENT_HYPOGLYCEMIA", "message": f"Critical low glucose: {latest} mg/dL"})
    elif latest < 70.0:
        alerts.append({"severity": "WARNING", "type": "LEVEL_1_HYPOGLYCEMIA", "message": f"Hypoglycemia warning: {latest} mg/dL"})
    elif latest > 250.0:
        alerts.append({"severity": "WARNING", "type": "SEVERE_HYPERGLYCEMIA", "message": f"Severe elevation: {latest} mg/dL"})
    return alerts
