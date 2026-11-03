"""MIND-DM: Negative Label Integrity & Classification State Validator.

Enforces strict disambiguation between true clinical negatives, censored outcomes,
and unobserved measurement gaps in compliance with biostatistical integrity.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class NegativeLabelValidator:
    """Validates negative label integrity and prevents false negative contamination."""

    @staticmethod
    def audit_cgm_negative_validity(
        has_event: bool,
        coverage_pct: float,
        is_censored: bool,
        min_coverage_threshold: float = 67.0,
    ) -> LabelStatus:
        """Ascertain categorical outcome state for binary CGM event tasks."""
        if has_event:
            return LabelStatus.VALID_POSITIVE

        if is_censored:
            return LabelStatus.CENSORED

        if coverage_pct < min_coverage_threshold:
            return LabelStatus.INSUFFICIENT_OBSERVATION

        return LabelStatus.VALID_NEGATIVE

    @staticmethod
    def audit_label_dataframe(
        df_labels: pd.DataFrame,
        status_column: str,
        target_column: str,
    ) -> Dict[str, Any]:
        """Verify that no CENSORED or INSUFFICIENT_OBSERVATION records were coerced to 0."""
        invalid_negative_mask = (
            df_labels[status_column].isin([LabelStatus.CENSORED.value, LabelStatus.INSUFFICIENT_OBSERVATION.value])
            & (df_labels[target_column] == 0)
        )
        violations = int(invalid_negative_mask.sum())

        return {
            "total_records": len(df_labels),
            "false_negative_violations": violations,
            "is_valid": (violations == 0),
            "status_distribution": df_labels[status_column].value_counts().to_dict(),
        }
