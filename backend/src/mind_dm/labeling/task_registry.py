"""MIND-DM: Central Prediction Task Registry.

Manages all official prediction task contracts for Track A and Track B,
providing validation, filtering, and query APIs.
"""

from typing import Dict, List, Optional
from mind_dm.labeling.task_contract import (
    LabelType,
    PredictionTaskContract,
    ResearchTrack,
    TaskStatus,
)


class TaskRegistry:
    """Master registry of all defined MIND-DM prediction tasks."""

    _TASKS: Dict[str, PredictionTaskContract] = {}

    @classmethod
    def register(cls, contract: PredictionTaskContract) -> None:
        """Register a prediction task contract."""
        cls._TASKS[contract.task_id] = contract

    @classmethod
    def get(cls, task_id: str) -> PredictionTaskContract:
        """Retrieve task contract by ID."""
        if task_id not in cls._TASKS:
            raise KeyError(f"Task '{task_id}' not found in registry.")
        return cls._TASKS[task_id]

    @classmethod
    def list_all(cls) -> List[PredictionTaskContract]:
        """List all registered task contracts."""
        return list(cls._TASKS.values())

    @classmethod
    def list_by_track(cls, track: ResearchTrack) -> List[PredictionTaskContract]:
        """Filter tasks by research track."""
        return [t for t in cls._TASKS.values() if t.research_track == track]

    @classmethod
    def list_by_status(cls, status: TaskStatus) -> List[PredictionTaskContract]:
        """Filter tasks by approval status."""
        return [t for t in cls._TASKS.values() if t.approval_status == status]

    @classmethod
    def list_active_tasks(cls) -> List[PredictionTaskContract]:
        """Return all active, executable tasks."""
        return cls.list_by_status(TaskStatus.ACTIVE)

    @classmethod
    def get_feasibility_matrix(cls) -> Dict[str, Dict[str, str]]:
        """Return matrix of task feasibility and status."""
        return {
            task_id: {
                "task_name": contract.task_name,
                "research_track": contract.research_track.value,
                "status": contract.approval_status.value,
                "blocking_reason": contract.blocking_reason or "N/A",
            }
            for task_id, contract in cls._TASKS.items()
        }


# ==============================================================================
# POPULATE TASK CONTRACTS
# ==============================================================================

# --- TRACK A: CGM TIME-SERIES INTELLIGENCE ---

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_A1_GLUCOSE_REGRESSION",
        task_name="Future Glucose Value Regression",
        research_track=ResearchTrack.TRACK_A,
        dataset_id="SHANGHAI_T1DM, SHANGHAI_T2DM",
        population="Ambulatory diabetic patients undergoing CGM monitoring",
        prediction_type="REGRESSION",
        prediction_index_time="t0 (Observation window terminus)",
        historical_lookback="96 steps (24 hours at 15-minute nominal rate)",
        forecast_horizon="15, 30, and 60 minutes",
        outcome_window="Specific future timestamps [t0+15m, t0+30m, t0+60m]",
        target_variable="glucose_canonical_value",
        target_unit="mg/dL",
        target_definition="Actual observed glucose value at target horizon within +/- 5-7.5 min tolerance",
        label_type=LabelType.CONTINUOUS,
        positive_class=None,
        negative_class=None,
        exclusion_criteria=["Windows with unobserved target within tolerance", "History lookback missingness > 30%"],
        outcome_availability="High in continuous segments",
        followup_requirements="Minimum 60 minutes post-index continuous CGM recording",
        censoring_policy="Marked as CENSORED if sensor session ends before target horizon",
        missing_outcome_policy="INSUFFICIENT_OBSERVATION; zero synthetic interpolation permitted",
        validation_strategy="Disjoint patient split (Train 70%, Val 15%, Test 15%)",
        evaluation_metrics=["RMSE", "MAE", "MAPE", "Clarke Error Grid (Zones A/B)"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 6; ISO 15197",
        approval_status=TaskStatus.ACTIVE,
        known_limitations="Sensor noise or sudden physical activity can introduce short-term variance.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_A2_SHORT_HORIZON_FORECASTING",
        task_name="Multi-Step Glucose Trajectory Forecasting",
        research_track=ResearchTrack.TRACK_A,
        dataset_id="SHANGHAI_T1DM, SHANGHAI_T2DM",
        population="Ambulatory diabetic patients undergoing CGM monitoring",
        prediction_type="SEQUENCE_FORECASTING",
        prediction_index_time="t0 (Observation window terminus)",
        historical_lookback="96 steps (24 hours)",
        forecast_horizon="60 minutes (4 future steps: 15m, 30m, 45m, 60m)",
        outcome_window="Future vector [t0+15m, t0+30m, t0+45m, t0+60m]",
        target_variable="glucose_trajectory_vector",
        target_unit="mg/dL",
        target_definition="Sequence of 4 consecutive future glucose readings",
        label_type=LabelType.MULTI_OUTPUT,
        positive_class=None,
        negative_class=None,
        exclusion_criteria=["Windows lacking complete 4-step observed target trajectory"],
        outcome_availability="High in uninterrupted sensor sessions",
        followup_requirements="Minimum 60 minutes post-index recording",
        censoring_policy="Censored if session terminates before t0 + 60m",
        missing_outcome_policy="Exclude window if any of the 4 steps is missing beyond tolerance",
        validation_strategy="Disjoint patient split",
        evaluation_metrics=["Vector RMSE", "Dynamic Time Warping (DTW)", "Continuous Glucose-Error Grid Analysis (CG-EGA)"],
        clinical_reference="International Consensus on Use of Continuous Glucose Monitoring (2017)",
        approval_status=TaskStatus.ACTIVE,
        known_limitations="Predictive uncertainty compounds with increasing horizon distance.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_A3_HYPOGLYCEMIA_PREDICTION",
        task_name="Short-Horizon Hypoglycemia Event Prediction (Level 1 & 2)",
        research_track=ResearchTrack.TRACK_A,
        dataset_id="SHANGHAI_T1DM, SHANGHAI_T2DM",
        population="Ambulatory diabetic patients undergoing CGM monitoring",
        prediction_type="BINARY_CLASSIFICATION",
        prediction_index_time="t0 (Observation window terminus)",
        historical_lookback="96 steps (24 hours)",
        forecast_horizon="30 and 60 minutes",
        outcome_window="(t0, t0 + 30m] and (t0, t0 + 60m]",
        target_variable="hypoglycemia_event_occurred",
        target_unit="Binary Indicator {0, 1}",
        target_definition="At least one observed glucose reading < 70 mg/dL (Level 1) or < 54 mg/dL (Level 2)",
        label_type=LabelType.BINARY,
        positive_class="Hypoglycemia Event in Future Window",
        negative_class="No Hypoglycemia Event in Future Window",
        exclusion_criteria=["Future window missingness > 33% (fewer than 2 valid readings in 30m window)"],
        outcome_availability="Medium (dependent on cohort glycemic variability)",
        followup_requirements="Minimum future observation window coverage >= 67%",
        censoring_policy="Censored if sensor is detached before horizon and no event observed",
        missing_outcome_policy="INSUFFICIENT_OBSERVATION; do not convert missing sensor gap into negative label",
        validation_strategy="Disjoint patient split with patient-clustered AUROC evaluation",
        evaluation_metrics=["AUROC", "AUPRC", "Sensitivity at 90% Specificity", "Brier Score", "F1-Score"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 6: Glycemic Targets",
        approval_status=TaskStatus.ACTIVE,
        known_limitations="PISA compression artifacts can trigger false positive events; conditioned via P13 signal quality score.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_A3_LEVEL_3_HYPOGLYCEMIA",
        task_name="Severe Hypoglycemia Event Prediction (Level 3)",
        research_track=ResearchTrack.TRACK_A,
        dataset_id="SHANGHAI_T1DM, SHANGHAI_T2DM",
        population="Ambulatory diabetic patients undergoing CGM monitoring",
        prediction_type="BINARY_CLASSIFICATION",
        prediction_index_time="t0",
        historical_lookback="96 steps",
        forecast_horizon="60 minutes",
        outcome_window="(t0, t0 + 60m]",
        target_variable="severe_clinical_hypoglycemia_assistance_event",
        target_unit="Binary Indicator",
        target_definition="Clinical event with severe cognitive impairment requiring assistance from another person",
        label_type=LabelType.BINARY,
        positive_class="Severe Clinical Event",
        negative_class="No Severe Clinical Event",
        exclusion_criteria=["All records; unmeasurable from pure CGM"],
        outcome_availability="Zero (not recorded in dataset)",
        followup_requirements="Clinical event logs",
        censoring_policy="N/A",
        missing_outcome_policy="BLOCKED",
        validation_strategy="N/A",
        evaluation_metrics=["N/A"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 6",
        approval_status=TaskStatus.BLOCKED,
        known_limitations="Level 3 cannot be established from glucose telemetry alone.",
        blocking_reason="Shanghai T1DM/T2DM datasets lack clinical logs of third-party assistance or emergency glucagon administration.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_A4_HYPERGLYCEMIA_PREDICTION",
        task_name="Short-Horizon Hyperglycemia Event Prediction (Above Range & Severe)",
        research_track=ResearchTrack.TRACK_A,
        dataset_id="SHANGHAI_T1DM, SHANGHAI_T2DM",
        population="Ambulatory diabetic patients undergoing CGM monitoring",
        prediction_type="BINARY_CLASSIFICATION",
        prediction_index_time="t0 (Observation window terminus)",
        historical_lookback="96 steps (24 hours)",
        forecast_horizon="30 and 60 minutes",
        outcome_window="(t0, t0 + 30m] and (t0, t0 + 60m]",
        target_variable="hyperglycemia_event_occurred",
        target_unit="Binary Indicator {0, 1}",
        target_definition="Observed reading > 180 mg/dL (Level 1) or > 250 mg/dL (Level 2 markedly elevated)",
        label_type=LabelType.BINARY,
        positive_class="Hyperglycemia Event in Future Window",
        negative_class="Within or Below Target Range in Future Window",
        exclusion_criteria=["Future window missingness > 33%"],
        outcome_availability="High in poorly controlled patients",
        followup_requirements="Future window coverage >= 67%",
        censoring_policy="Censored if sensor is disconnected before horizon",
        missing_outcome_policy="INSUFFICIENT_OBSERVATION; do not treat missing gap as negative",
        validation_strategy="Disjoint patient split",
        evaluation_metrics=["AUROC", "AUPRC", "Balanced Accuracy", "Brier Score"],
        clinical_reference="International Consensus on Time in Range (2019); ADA Standards of Care (2026)",
        approval_status=TaskStatus.ACTIVE,
        known_limitations="Postprandial surges depend strongly on unrecorded meal carbohydrates and bolus timing.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_A5_CGM_SUMMARY_ESTIMATION",
        task_name="Future Time-In-Range and Glycemic Profile Estimation",
        research_track=ResearchTrack.TRACK_A,
        dataset_id="SHANGHAI_T1DM, SHANGHAI_T2DM",
        population="Ambulatory diabetic patients undergoing CGM monitoring",
        prediction_type="MULTI_OUTPUT_REGRESSION",
        prediction_index_time="t0",
        historical_lookback="96 steps (24 hours)",
        forecast_horizon="2 hours and 4 hours",
        outcome_window="(t0, t0 + 2h] or (t0, t0 + 4h]",
        target_variable="cgm_summary_vector (TIR, TBR, TAR, CV)",
        target_unit="Percentage [0.0, 100.0]",
        target_definition="Continuous percentage of future observations within respective glycemic ranges",
        label_type=LabelType.MULTI_OUTPUT,
        positive_class=None,
        negative_class=None,
        exclusion_criteria=["Future evaluation window with valid data coverage < 70%"],
        outcome_availability="High in continuous monitoring segments",
        followup_requirements="Minimum 70% valid readings across evaluation window",
        censoring_policy="Censored if session duration < 70% of evaluation window",
        missing_outcome_policy="INSUFFICIENT_OBSERVATION; do not calculate summary on sparse coverage",
        validation_strategy="Disjoint patient split",
        evaluation_metrics=["Multi-Output RMSE", "Multi-Output MAE", "R-squared"],
        clinical_reference="International Consensus on Time in Range (2019)",
        approval_status=TaskStatus.ACTIVE,
        known_limitations="Short evaluation windows (2-4h) exhibit higher variance than standard 14-day TIR.",
    )
)

# --- TRACK B: LONGITUDINAL TYPE 2 DIABETES & INPATIENT INTELLIGENCE ---

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_B1_HBA1C_REGRESSION",
        task_name="Future Continuous HbA1c Regression (3, 6, 12 Months)",
        research_track=ResearchTrack.TRACK_B,
        dataset_id="UCI_130_INPATIENT",
        population="Diabetic inpatient admissions",
        prediction_type="REGRESSION",
        prediction_index_time="Discharge timestamp",
        historical_lookback="Prior inpatient history",
        forecast_horizon="3, 6, 12 months",
        outcome_window="Post-discharge outpatient follow-up",
        target_variable="hba1c_continuous_pct",
        target_unit="% (NGSP)",
        target_definition="Continuous outpatient laboratory HbA1c value",
        label_type=LabelType.CONTINUOUS,
        positive_class=None,
        negative_class=None,
        exclusion_criteria=["All encounters; dataset lacks continuous longitudinal outpatient HbA1c panels"],
        outcome_availability="Zero (only episodic categorical inpatient results recorded)",
        followup_requirements="Longitudinal outpatient laboratory registry",
        censoring_policy="N/A",
        missing_outcome_policy="BLOCKED",
        validation_strategy="N/A",
        evaluation_metrics=["N/A"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 6",
        approval_status=TaskStatus.BLOCKED,
        known_limitations="UCI 130 does not record continuous HbA1c; a1c_result is purely categorical (>7, >8, Norm, None).",
        blocking_reason="UCI 130 lacks longitudinal outpatient continuous HbA1c laboratory panels.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_B2_HBA1C_DETERIORATION",
        task_name="Longitudinal HbA1c Deterioration on Repeat Admission",
        research_track=ResearchTrack.TRACK_B,
        dataset_id="UCI_130_INPATIENT",
        population="Patients with multiple hospital admissions and repeat HbA1c testing",
        prediction_type="BINARY_CLASSIFICATION",
        prediction_index_time="Index admission discharge",
        historical_lookback="All encounters at or prior to index admission",
        forecast_horizon="Subsequent hospital admission",
        outcome_window="Between index discharge and repeat admission",
        target_variable="hba1c_deterioration_indicator",
        target_unit="Binary Indicator",
        target_definition="Transition from Norm/<=7 to >8 on subsequent admission",
        label_type=LabelType.BINARY,
        positive_class="Categorical HbA1c Deterioration (>8%)",
        negative_class="Maintained or Improved Glycemic Category",
        exclusion_criteria=["Patients with only 1 encounter", "Patients lacking HbA1c test at both admissions"],
        outcome_availability="Very low (< 2% of cohort satisfies double testing requirement)",
        followup_requirements="Subsequent admission with recorded a1c_result",
        censoring_policy="Censored if no subsequent admission or no subsequent HbA1c test",
        missing_outcome_policy="UNKNOWN; cannot impute missing laboratory testing",
        validation_strategy="Grouped patient split",
        evaluation_metrics=["AUROC", "AUPRC", "Brier Score"],
        clinical_reference="ADA Standards of Care (2026), Section 6",
        approval_status=TaskStatus.PROPOSED,
        known_limitations="Severe indication bias: in-hospital HbA1c was ordered for only ~17% of admissions.",
        blocking_reason="Statistical power limited by very low double-tested repeat admission sample size.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_B3_INPATIENT_POOR_GLYCEMIC_CONTROL",
        task_name="Severe Inpatient Poor Glycemic Control Prediction",
        research_track=ResearchTrack.TRACK_B,
        dataset_id="UCI_130_INPATIENT",
        population="Adult inpatient hospitalizations for diabetes",
        prediction_type="BINARY_CLASSIFICATION",
        prediction_index_time="Admission timestamp (t0)",
        historical_lookback="Prior admission history and baseline admission covariates",
        forecast_horizon="Hospitalization episode (1 to 14 days)",
        outcome_window="Entire duration of admission",
        target_variable="severe_hyperglycemia_indicator",
        target_unit="Binary Indicator {0, 1}",
        target_definition="Recorded serum glucose > 300 mg/dL or a1c_result > 8% during admission",
        label_type=LabelType.BINARY,
        positive_class="Severe Inpatient Glycemic Derangement",
        negative_class="Controlled or Mildly Elevated Glycemia",
        exclusion_criteria=["Length of stay < 1 day or > 14 days"],
        outcome_availability="High across tested encounters (~10% prevalence)",
        followup_requirements="Completion of inpatient admission",
        censoring_policy="In-hospital death before testing treated as competing risk",
        missing_outcome_policy="Categorized as negative if no severe measurement recorded during stay",
        validation_strategy="Grouped patient partition (zero patient split overlap)",
        evaluation_metrics=["AUROC", "AUPRC", "Sensitivity", "Specificity", "Brier Score"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 16: Diabetes Care in the Hospital",
        approval_status=TaskStatus.ACTIVE,
        known_limitations="Testing frequency governed by clinical protocol and patient severity.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_B4_MEDICATION_AWARE_DETERIORATION",
        task_name="Medication-Aware 30-Day Readmission & Deterioration Risk",
        research_track=ResearchTrack.TRACK_B,
        dataset_id="UCI_130_INPATIENT",
        population="Diabetic inpatient admissions with LOS 1-14 days",
        prediction_type="BINARY_CLASSIFICATION",
        prediction_index_time="Discharge timestamp (t0)",
        historical_lookback="Complete hospitalization record up to discharge",
        forecast_horizon="30 days post-discharge",
        outcome_window="(t0, t0 + 30 days]",
        target_variable="readmission_30d_binary",
        target_unit="Binary Indicator {0, 1}",
        target_definition="Unplanned inpatient readmission within 30 days of discharge",
        label_type=LabelType.BINARY,
        positive_class="30-Day Unplanned Inpatient Readmission",
        negative_class="No 30-Day Inpatient Readmission",
        exclusion_criteria=["In-hospital mortality (discharge_disposition_id in [11, 13, 14, 19, 20, 21])", "LOS < 1 or > 14 days"],
        outcome_availability="100% complete across eligible encounters",
        followup_requirements="30-day tracking window within participating hospital system",
        censoring_policy="Discharge to hospice censored from readmission risk analysis",
        missing_outcome_policy="Explicitly tracked in UCI 130 canonical encounters",
        validation_strategy="Grouped patient split (all admissions for patient P in same partition)",
        evaluation_metrics=["AUROC", "AUPRC", "Delta AUROC (Model B vs Model A)", "Brier Score", "Expected Calibration Error (ECE)"],
        clinical_reference="CMS Hospital Readmissions Reduction Program (HRRP); ADA Standards of Care (2026)",
        approval_status=TaskStatus.ACTIVE,
        known_limitations="Out-of-network readmissions to non-participating hospitals cannot be captured.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_B5_INCIDENT_CARDIOVASCULAR",
        task_name="Incident Major Adverse Cardiovascular Event (MACE) Prediction",
        research_track=ResearchTrack.TRACK_B,
        dataset_id="UCI_130_INPATIENT",
        population="Diabetic patients free of cardiovascular disease at baseline",
        prediction_type="TIME_TO_EVENT / BINARY_CLASSIFICATION",
        prediction_index_time="Index discharge timestamp",
        historical_lookback="12-month disease-free washout period",
        forecast_horizon="1, 3, and 5 years",
        outcome_window="Post-index prospective follow-up",
        target_variable="incident_mace_event",
        target_unit="Time to Event / Binary",
        target_definition="First occurrence of acute myocardial infarction (ICD-9 410.x), stroke (430-436.x), or cardiovascular death",
        label_type=LabelType.TIME_TO_EVENT,
        positive_class="Incident MACE Event",
        negative_class="MACE-Free Survival",
        exclusion_criteria=["Patients with pre-existing CVD during 12-month washout period"],
        outcome_availability="Zero (lacks outpatient follow-up)",
        followup_requirements="Multi-year prospective longitudinal outpatient linkage",
        censoring_policy="Loss to follow-up or non-CVD death treated as censoring / competing risk",
        missing_outcome_policy="BLOCKED",
        validation_strategy="N/A",
        evaluation_metrics=["N/A"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 10: Cardiovascular Disease",
        approval_status=TaskStatus.BLOCKED,
        known_limitations="Cannot distinguish incident from prevalent CVD in episodic hospital data.",
        blocking_reason="UCI 130 dataset lacks longitudinal outpatient follow-up and baseline disease-free verification.",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_B6_INCIDENT_KIDNEY_DISEASE",
        task_name="Incident Chronic Kidney Disease Progression Prediction",
        research_track=ResearchTrack.TRACK_B,
        dataset_id="UCI_130_INPATIENT",
        population="Diabetic patients free of CKD at baseline",
        prediction_type="TIME_TO_EVENT / BINARY_CLASSIFICATION",
        prediction_index_time="Index discharge timestamp",
        historical_lookback="12-month baseline washout",
        forecast_horizon="1, 3, and 5 years",
        outcome_window="Prospective outpatient follow-up",
        target_variable="incident_dkd_event",
        target_unit="Time to Event / Binary",
        target_definition="eGFR decline < 60 mL/min/1.73m2, persistent uACR >= 30 mg/g, or ICD-9 250.4x/585.x",
        label_type=LabelType.TIME_TO_EVENT,
        positive_class="Incident CKD / DKD Event",
        negative_class="Renal Function Preserved",
        exclusion_criteria=["Patients with baseline renal failure"],
        outcome_availability="Zero (renal labs not tracked longitudinally)",
        followup_requirements="Prospective ambulatory lab surveillance",
        censoring_policy="Censored at last recorded renal lab",
        missing_outcome_policy="BLOCKED",
        validation_strategy="N/A",
        evaluation_metrics=["N/A"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 11: Chronic Kidney Disease",
        approval_status=TaskStatus.BLOCKED,
        known_limitations="Serum creatinine and urine albumin are absent in UCI 130.",
        blocking_reason="UCI 130 lacks longitudinal outpatient laboratory markers (eGFR, uACR, serum creatinine).",
    )
)

TaskRegistry.register(
    PredictionTaskContract(
        task_id="TASK_B7_INCIDENT_RETINOPATHY",
        task_name="Incident Diabetic Retinopathy Prediction",
        research_track=ResearchTrack.TRACK_B,
        dataset_id="UCI_130_INPATIENT",
        population="Diabetic patients free of retinopathy at baseline",
        prediction_type="TIME_TO_EVENT / BINARY_CLASSIFICATION",
        prediction_index_time="Index discharge timestamp",
        historical_lookback="12-month baseline washout",
        forecast_horizon="1, 3, and 5 years",
        outcome_window="Prospective outpatient follow-up",
        target_variable="incident_retinopathy_event",
        target_unit="Time to Event / Binary",
        target_definition="Documented non-proliferative/proliferative diabetic retinopathy (ICD-9 250.5x, 362.0x) on retinal exam",
        label_type=LabelType.TIME_TO_EVENT,
        positive_class="Incident Retinopathy Event",
        negative_class="Retinopathy-Free Survival",
        exclusion_criteria=["Pre-existing retinopathy at baseline"],
        outcome_availability="Zero (no ophthalmology records)",
        followup_requirements="Annual dilated eye examination or retinal fundus imaging",
        censoring_policy="Censored at last ophthalmic screening",
        missing_outcome_policy="BLOCKED",
        validation_strategy="N/A",
        evaluation_metrics=["N/A"],
        clinical_reference="ADA Standards of Care in Diabetes (2026), Section 12: Retinopathy, Neuropathy, and Foot Care",
        approval_status=TaskStatus.BLOCKED,
        known_limitations="Episodic inpatient EHR contains virtually zero ambulatory ophthalmic examinations.",
        blocking_reason="UCI 130 lacks longitudinal ophthalmology records, retinal imaging, and dilated eye exam documentation.",
    )
)
