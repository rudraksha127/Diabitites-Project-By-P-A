"""MIND-DM: Unit & Integration Tests for Cohort Attrition & Feasibility Gate (V2-P21).

Verifies STROBE/CONSORT compliance, distinct patient accounting,
mortality/hospice exclusions, T1D/T2D strict segregation, and feasibility gate decisions.
"""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data.cohort.cohort_builder import (
    AttritionStep,
    CohortAttritionReport,
    CohortBuilder,
    CohortIdentifier,
)
from mind_dm.data.cohort.feasibility_evaluator import (
    CohortFeasibilityScorecard,
    DataFeasibilityEvaluator,
    FeasibilityDecisionEnum,
    SubgroupAdequacyMetric,
)


@pytest.fixture
def sample_uci_raw_df() -> pd.DataFrame:
    """Creates synthetic UCI 130 raw DataFrame mimicking real attributes."""
    data = {
        "encounter_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "patient_nbr": [101, 101, 102, 103, 104, 105, 106, 107, 108, 109],
        "time_in_hospital": [3, 4, 15, 2, 1, 5, 6, 4, 3, 2],  # encounter 3 has LOS=15 (>14)
        "num_lab_procedures": [40, 35, 20, 0, 50, 12, 45, 30, 25, 60],  # encounter 4 has 0 labs
        "discharge_disposition_id": [1, 1, 1, 1, 11, 1, 13, 1, 1, 1],  # 5 is death(11), 7 is hospice(13)
        "diabetesMed": ["Yes", "Yes", "No", "Yes", "Yes", "No", "Yes", "Yes", "Yes", "No"],
        "readmitted": ["<30", ">30", "NO", "<30", "NO", "NO", "<30", "<30", "NO", "NO"],
        "gender": ["Female", "Female", "Male", "Male", "Female", "Male", "Female", "Male", "Female", "Male"],
        "age": ["[50-60)", "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[40-50)", "[50-60)", "[60-70)", "[70-80)", "[50-60)"],
    }
    return pd.DataFrame(data)


@pytest.fixture
def sample_indian_raw_df() -> pd.DataFrame:
    """Creates synthetic Indian outpatient DataFrame."""
    records = []
    # Patient 1: 4 visits
    for i in range(4):
        records.append({
            "patient_id": "IND_001",
            "visit_date": f"2024-0{i+1}-15",
            "hba1c": 7.5 + (i * 0.2),
            "medication_adherence": "High",
            "gender": "Female",
            "age": 52,
        })
    # Patient 2: 3 visits
    for i in range(3):
        records.append({
            "patient_id": "IND_002",
            "visit_date": f"2024-0{i*3+1}-10",
            "hba1c": 8.5 - (i * 0.1),
            "medication_adherence": "Medium",
            "gender": "Male",
            "age": 61,
        })
    # Patient 3: only 1 visit (insufficient follow-up)
    records.append({
        "patient_id": "IND_003",
        "visit_date": "2024-01-20",
        "hba1c": 6.8,
        "medication_adherence": "High",
        "gender": "Female",
        "age": 45,
    })
    # Patient 4: 3 visits, one with missing HbA1c
    for i in range(3):
        records.append({
            "patient_id": "IND_004",
            "visit_date": f"2024-0{i+2}-01",
            "hba1c": 7.2 if i < 2 else np.nan,
            "medication_adherence": "Low",
            "gender": "Male",
            "age": 58,
        })
    return pd.DataFrame(records)


class TestCohortAttritionAndAccounting:
    """Verifies strict cohort filtering and patient accounting."""

    def test_uci_inpatient_attrition_filters_mortality_and_hospice(self, sample_uci_raw_df):
        filtered_df, report = CohortBuilder.filter_uci_inpatient_cohort(sample_uci_raw_df)

        assert report.initial_records == 10
        assert report.initial_distinct_patients == 9  # patient 101 has 2 records

        # Exclusions:
        # Step 2: discharge disposition 11 (patient 104) and 13 (patient 106) -> 2 excluded
        # Step 3: LOS 15 (patient 102) -> 1 excluded
        # Step 4: labs 0 (patient 103) -> 1 excluded
        # Remaining: 6 records
        assert len(filtered_df) == 6
        assert report.final_records == 6
        assert report.final_distinct_patients <= report.initial_distinct_patients

        # Confirm mortality & hospice are strictly absent
        assert not filtered_df["discharge_disposition_id"].isin({11, 13, 14, 19, 20, 21}).any()
        # Confirm valid acute LOS
        assert (filtered_df["time_in_hospital"] >= 1).all()
        assert (filtered_df["time_in_hospital"] <= 14).all()
        # Confirm lab surveillance
        assert (filtered_df["num_lab_procedures"] >= 1).all()

        # Check positive events (<30)
        # Encounters remaining: 1 (<30), 2 (>30), 6 (NO), 8 (<30), 9 (NO), 10 (NO) -> 2 '<30'
        assert report.positive_event_count == 2
        assert report.event_prevalence_pct == pytest.approx(33.33, abs=0.1)

    def test_attrition_monotonicity(self, sample_uci_raw_df):
        _, report = CohortBuilder.filter_uci_inpatient_cohort(sample_uci_raw_df)

        prev_recs = report.initial_records
        prev_pats = report.initial_distinct_patients

        for step in report.steps:
            assert step.records_remaining <= prev_recs
            assert step.patients_remaining <= prev_pats
            assert step.records_excluded >= 0
            assert step.patients_excluded >= 0
            prev_recs = step.records_remaining
            prev_pats = step.patients_remaining

    def test_indian_outpatient_attrition_filters_short_followup(self, sample_indian_raw_df):
        filtered_df, report = CohortBuilder.filter_outpatient_indian_cohort(
            sample_indian_raw_df, min_visits=3
        )

        assert report.initial_records == 11
        assert report.initial_distinct_patients == 4

        # Patient IND_003 had only 1 visit -> excluded
        assert "IND_003" not in filtered_df["patient_id"].values
        # Patient IND_004 had visit with missing HbA1c -> that visit excluded
        assert filtered_df["hba1c"].notna().all()

        assert report.final_distinct_patients == 3
        assert report.positive_event_count >= 1

    def test_strict_shanghai_t1d_t2d_isolation(self):
        summaries = CohortBuilder.get_track_a_shanghai_summary()
        assert "T1D" in summaries
        assert "T2D" in summaries

        t1d = summaries["T1D"]
        t2d = summaries["T2D"]

        assert t1d.cohort_id == CohortIdentifier.TRACK_A1_SHANGHAI_T1D
        assert t2d.cohort_id == CohortIdentifier.TRACK_A2_SHANGHAI_T2D
        assert t1d.final_distinct_patients == 12
        assert t2d.final_distinct_patients == 105
        assert t1d.final_records == 15695
        assert t2d.final_records == 112287

        # Invariant: Cohort IDs and populations must remain strictly separate
        assert t1d.cohort_id != t2d.cohort_id
        assert t1d.target_population_name != t2d.target_population_name


class TestFeasibilityEvaluator:
    """Verifies feasibility evaluation logic and formal gate decisions."""

    def test_uci_inpatient_evaluator_decision_go(self, sample_uci_raw_df):
        filtered_df, report = CohortBuilder.filter_uci_inpatient_cohort(sample_uci_raw_df)
        scorecard = DataFeasibilityEvaluator.evaluate_inpatient_uci(filtered_df, report)

        assert scorecard.cohort_id == CohortIdentifier.TRACK_B1_UCI_INPATIENT
        assert scorecard.decision == FeasibilityDecisionEnum.GO
        assert scorecard.follow_up_duration_days_median > 0
        assert len(scorecard.subgroups) > 0

    def test_indian_outpatient_evaluator_decision_go(self, sample_indian_raw_df):
        filtered_df, report = CohortBuilder.filter_outpatient_indian_cohort(sample_indian_raw_df)
        scorecard = DataFeasibilityEvaluator.evaluate_outpatient_india(filtered_df, report)

        assert scorecard.cohort_id == CohortIdentifier.TRACK_B2_INDIA_OUTPATIENT
        assert scorecard.decision == FeasibilityDecisionEnum.GO
        assert scorecard.repeated_outcome_coverage_pct > 0.0

    def test_shanghai_cgm_telemetry_evaluations_enforces_revise_on_t1d(self):
        t1d_card = DataFeasibilityEvaluator.evaluate_cgm_telemetry(
            cohort_id=CohortIdentifier.TRACK_A1_SHANGHAI_T1D,
            distinct_patients=12,
            total_readings=15695,
            prevalence_pct=2.37,
            endpoint_name="Nocturnal Hypoglycemic Event Alert",
            target_name="Type 1 Diabetes Mellitus CGM Telemetry",
            mean_sensor_days=10.22,
        )

        assert t1d_card.decision == FeasibilityDecisionEnum.REVISE
        assert t1d_card.mitigation_or_scope_adjustment is not None
        assert "pilot/benchmark" in t1d_card.mitigation_or_scope_adjustment

        t2d_card = DataFeasibilityEvaluator.evaluate_cgm_telemetry(
            cohort_id=CohortIdentifier.TRACK_A2_SHANGHAI_T2D,
            distinct_patients=105,
            total_readings=112287,
            prevalence_pct=38.90,
            endpoint_name="Glycemic Excursion Alert",
            target_name="Type 2 Diabetes Mellitus CGM Telemetry",
            mean_sensor_days=10.73,
        )

        assert t2d_card.decision == FeasibilityDecisionEnum.GO
        assert t2d_card.mitigation_or_scope_adjustment is None
