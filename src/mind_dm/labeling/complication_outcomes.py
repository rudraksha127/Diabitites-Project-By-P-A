"""MIND-DM: Chronic Complication Outcome Specifications & Feasibility Protocols.

Formalizes clinical outcome definitions and ICD-9 code criteria for Cardiovascular (B5),
Kidney (B6), and Retinopathy (B7) incident outcomes, documenting feasibility gating.
"""

from typing import Any, Dict, List, Optional
import pandas as pd

from mind_dm.labeling.task_contract import TaskStatus


class ComplicationOutcomeProtocol:
    """Outcome adjudication protocol and ICD-9 mapping for chronic diabetic complications."""

    ICD9_REGISTRY: Dict[str, Dict[str, Any]] = {
        "CARDIOVASCULAR": {
            "name": "Major Adverse Cardiovascular Events (MACE)",
            "primary_codes": ["410", "411", "412", "413", "414", "428", "430", "431", "433", "434", "436"],
            "description": "Acute myocardial infarction, ischemic heart disease, congestive heart failure, stroke.",
            "washout_months": 12,
            "min_followup_years": 1,
        },
        "KIDNEY": {
            "name": "Diabetic Kidney Disease / Renal Impairment",
            "primary_codes": ["250.4", "585"],
            "description": "Diabetic nephropathy, chronic kidney disease stages 1-5, ESRD.",
            "washout_months": 12,
            "min_followup_years": 1,
        },
        "RETINOPATHY": {
            "name": "Diabetic Retinopathy",
            "primary_codes": ["250.5", "362.0"],
            "description": "Non-proliferative and proliferative diabetic retinopathy.",
            "washout_months": 12,
            "min_followup_years": 1,
        },
    }

    @classmethod
    def audit_cohort_complication_feasibility(
        cls,
        dataset_name: str,
        is_longitudinal_outpatient: bool,
        has_baseline_washout: bool,
        has_post_discharge_surveillance: bool,
    ) -> Dict[str, Any]:
        """Audit dataset suitability for incident complication modeling."""
        if not (is_longitudinal_outpatient and has_baseline_washout and has_post_discharge_surveillance):
            return {
                "dataset_name": dataset_name,
                "status": TaskStatus.BLOCKED.value,
                "reason": (
                    f"Dataset '{dataset_name}' does not meet clinical requirements: "
                    "requires longitudinal outpatient linkage, verified disease-free baseline washout (>= 12m), "
                    "and multi-year post-index clinical surveillance."
                ),
                "tasks_blocked": ["TASK_B5_INCIDENT_CARDIOVASCULAR", "TASK_B6_INCIDENT_KIDNEY_DISEASE", "TASK_B7_INCIDENT_RETINOPATHY"],
            }

        return {
            "dataset_name": dataset_name,
            "status": TaskStatus.ACTIVE.value,
            "reason": "Meets clinical surveillance criteria.",
            "tasks_blocked": [],
        }
