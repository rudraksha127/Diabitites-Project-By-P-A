"""MIND-DM: Track B Glycemic & Deterioration Target Generator.

Evaluates acute inpatient poor glycemic control (Task B3) and medication-aware
30-day readmission risk (Task B4), while formally logging feasibility barriers for Task B1.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class InpatientGlycemicTargetGenerator:
    """Evaluates acute inpatient glycemic control and readmission targets."""

    @staticmethod
    def evaluate_severe_glycemic_control(df_encounter: pd.Series) -> Dict[str, Any]:
        """Evaluate Task B3: Severe poor glycemic control during admission.
        
        Definition: Recorded serum glucose > 300 mg/dL or a1c_result > 8%.
        """
        a1c = str(df_encounter.get("a1c_result", "")).strip()
        max_glu = str(df_encounter.get("max_glu_serum", "")).strip()

        is_a1c_high = a1c in [">8", "> 8", "HIGH"]
        is_glu_high = max_glu in [">300", "> 300"]

        severe_event = int(is_a1c_high or is_glu_high)
        has_any_lab = pd.notna(df_encounter.get("a1c_result")) or pd.notna(df_encounter.get("max_glu_serum"))

        return {
            "severe_glycemic_control_event": severe_event,
            "is_a1c_gt_8": int(is_a1c_high),
            "is_glu_gt_300": int(is_glu_high),
            "had_glycemic_lab_tested": int(has_any_lab),
            "label_status": LabelStatus.VALID_POSITIVE.value if severe_event else LabelStatus.VALID_NEGATIVE.value,
        }

    @staticmethod
    def evaluate_medication_aware_readmission(
        df_encounter: pd.Series,
        mortality_discharge_codes: List[int] = [11, 13, 14, 19, 20, 21],
    ) -> Dict[str, Any]:
        """Evaluate Task B4: 30-day unplanned readmission outcome."""
        disposition_id = df_encounter.get("discharge_disposition_id", -1)
        try:
            disposition_int = int(disposition_id)
        except (ValueError, TypeError):
            disposition_int = -1

        # Check for in-hospital mortality / hospice censoring
        if disposition_int in mortality_discharge_codes:
            return {
                "readmission_30d_target": np.nan,
                "label_status": LabelStatus.CENSORED.value,
                "censoring_reason": f"Patient expired in-hospital or discharged to hospice (disposition={disposition_int}).",
                "is_eligible": False,
            }

        # Check binary readmission column
        readmit_val = df_encounter.get("readmission_30d_binary", np.nan)
        if pd.isna(readmit_val):
            raw_readmit = str(df_encounter.get("readmitted", "")).upper()
            readmit_val = 1 if "<30" in raw_readmit else 0

        target_int = int(readmit_val)

        return {
            "readmission_30d_target": target_int,
            "label_status": (
                LabelStatus.VALID_POSITIVE.value if target_int == 1 else LabelStatus.VALID_NEGATIVE.value
            ),
            "censoring_reason": None,
            "is_eligible": True,
        }
