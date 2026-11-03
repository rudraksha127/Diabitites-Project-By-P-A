"""Unit tests for Track B inpatient targets and complication feasibility protocols."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.labeling.hba1c_labels import InpatientGlycemicTargetGenerator
from mind_dm.labeling.complication_outcomes import ComplicationOutcomeProtocol
from mind_dm.labeling.task_contract import LabelStatus, TaskStatus


class TestTrackBInpatientLabels:
    def test_severe_glycemic_control_evaluation(self):
        # Case 1: High A1C (>8)
        row1 = pd.Series({"a1c_result": ">8", "max_glu_serum": "Norm"})
        res1 = InpatientGlycemicTargetGenerator.evaluate_severe_glycemic_control(row1)
        assert res1["severe_glycemic_control_event"] == 1
        assert res1["is_a1c_gt_8"] == 1
        assert res1["is_glu_gt_300"] == 0

        # Case 2: High serum glucose (>300)
        row2 = pd.Series({"a1c_result": "Norm", "max_glu_serum": ">300"})
        res2 = InpatientGlycemicTargetGenerator.evaluate_severe_glycemic_control(row2)
        assert res2["severe_glycemic_control_event"] == 1
        assert res2["is_glu_gt_300"] == 1

        # Case 3: Controlled
        row3 = pd.Series({"a1c_result": "Norm", "max_glu_serum": "Norm"})
        res3 = InpatientGlycemicTargetGenerator.evaluate_severe_glycemic_control(row3)
        assert res3["severe_glycemic_control_event"] == 0

    def test_readmission_evaluation_and_mortality_censoring(self):
        # Normal discharge, readmitted within 30 days
        row_readmit = pd.Series({"discharge_disposition_id": 1, "readmission_30d_binary": 1})
        res_readmit = InpatientGlycemicTargetGenerator.evaluate_medication_aware_readmission(row_readmit)
        assert res_readmit["is_eligible"] is True
        assert res_readmit["readmission_30d_target"] == 1
        assert res_readmit["label_status"] == LabelStatus.VALID_POSITIVE.value

        # Normal discharge, not readmitted within 30 days
        row_clean = pd.Series({"discharge_disposition_id": 1, "readmission_30d_binary": 0})
        res_clean = InpatientGlycemicTargetGenerator.evaluate_medication_aware_readmission(row_clean)
        assert res_clean["is_eligible"] is True
        assert res_clean["readmission_30d_target"] == 0
        assert res_clean["label_status"] == LabelStatus.VALID_NEGATIVE.value

        # Patient expired in hospital (discharge_disposition_id = 11) -> CENSORED
        row_expired = pd.Series({"discharge_disposition_id": 11, "readmission_30d_binary": 0})
        res_expired = InpatientGlycemicTargetGenerator.evaluate_medication_aware_readmission(row_expired)
        assert res_expired["is_eligible"] is False
        assert np.isnan(res_expired["readmission_30d_target"])
        assert res_expired["label_status"] == LabelStatus.CENSORED.value

    def test_complication_feasibility_audit(self):
        audit = ComplicationOutcomeProtocol.audit_cohort_complication_feasibility(
            dataset_name="UCI_130_INPATIENT",
            is_longitudinal_outpatient=False,
            has_baseline_washout=False,
            has_post_discharge_surveillance=False,
        )
        assert audit["status"] == TaskStatus.BLOCKED.value
        assert "TASK_B5_INCIDENT_CARDIOVASCULAR" in audit["tasks_blocked"]
        assert "TASK_B6_INCIDENT_KIDNEY_DISEASE" in audit["tasks_blocked"]
        assert "TASK_B7_INCIDENT_RETINOPATHY" in audit["tasks_blocked"]
