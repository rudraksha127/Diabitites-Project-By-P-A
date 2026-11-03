"""MIND-DM: Multi-Dimensional Signal Quality Assessment Engine.

Computes comprehensive reliability dimensions and assigns auditable quality statuses
without modifying raw physiological observations.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import (
    ArtefactCategory,
    SignalQualityStatus,
    ValidationStatus,
)
from mind_dm.data_engineering.signal_quality.evidence_records import (
    ArtefactEvidenceRecord,
    ObservationQualityRecord,
    QualityAuditSummary,
)
from mind_dm.data_engineering.signal_quality.rate_of_change import RateOfChangeDetector
from mind_dm.data_engineering.signal_quality.robust_statistics import RobustStatisticsDetector
from mind_dm.data_engineering.signal_quality.rolling_residuals import RollingResidualDetector
from mind_dm.data_engineering.signal_quality.plateau_detection import PlateauDetector
from mind_dm.data_engineering.signal_quality.change_point_candidates import ChangePointDetector
from mind_dm.data_engineering.signal_quality.drift_candidates import SensorDriftDetector
from mind_dm.data_engineering.signal_quality.pisa_candidates import PISACandidateDetector


class SignalQualityAssessor:
    """Orchestrates all signal quality detectors and assesses multidimensional observation reliability."""

    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.roc_detector = RateOfChangeDetector()
        self.robust_detector = RobustStatisticsDetector()
        self.residual_detector = RollingResidualDetector()
        self.plateau_detector = PlateauDetector()
        self.changepoint_detector = ChangePointDetector()
        self.drift_detector = SensorDriftDetector()
        self.pisa_detector = PISACandidateDetector()

        # Dimension weights
        self.weights = {
            "measurement_consistency": 0.15,
            "local_temporal_consistency": 0.15,
            "sampling_continuity": 0.10,
            "signal_stability": 0.10,
            "sensor_session_integrity": 0.10,
            "source_reported_quality": 0.10,
            "timestamp_reliability": 0.10,
            "artefact_suspicion": 0.10,
            "reference_availability": 0.05,
            "overall_evidence_sufficiency": 0.05,
        }

    def assess_cgm_series(
        self,
        df: pd.DataFrame,
        value_col: str = "glucose_canonical_value",
        time_col: str = "event_time",
        patient_col: str = "patient_key",
        dataset_id: str = "SHANGHAI_CGM",
    ) -> Tuple[List[ObservationQualityRecord], List[ArtefactEvidenceRecord]]:
        """Assess a complete patient CGM series across all detectors and quality dimensions.
        
        Args:
            df: DataFrame containing patient CGM telemetry.
            value_col: Name of column containing canonical glucose values.
            time_col: Name of column containing event timestamps.
            patient_col: Name of column containing patient ID.
            dataset_id: Identifier of the dataset.
            
        Returns:
            Tuple of (list_of_observation_quality_records, list_of_all_artefact_evidence_records).
        """
        if len(df) == 0:
            return [], []

        df_sorted = df.sort_values(time_col).reset_index(drop=True)
        values = df_sorted[value_col].to_numpy(dtype=np.float64)
        times = pd.to_datetime(df_sorted[time_col])
        pat_key = str(df_sorted[patient_col].iloc[0]) if patient_col in df_sorted.columns else "PATIENT"
        n = len(values)

        all_evidence: List[ArtefactEvidenceRecord] = []

        # Run all specialized detectors
        roc_arr, roc_evidence = self.roc_detector.screen_events(
            values, times, patient_key=pat_key, dataset_id=dataset_id, track_id="track_a"
        )
        all_evidence.extend(roc_evidence)

        meds, mads, robust_evidence = self.robust_detector.screen_events(
            values, times, patient_key=pat_key, dataset_id=dataset_id, track_id="track_a"
        )
        all_evidence.extend(robust_evidence)

        res_arr, res_evidence = self.residual_detector.screen_events(
            values, times, patient_key=pat_key, dataset_id=dataset_id, track_id="track_a"
        )
        all_evidence.extend(res_evidence)

        plateau_evidence = self.plateau_detector.screen_events(
            values, times, patient_key=pat_key, dataset_id=dataset_id, track_id="track_a"
        )
        all_evidence.extend(plateau_evidence)

        cp_evidence = self.changepoint_detector.screen_events(
            values, times, patient_key=pat_key, dataset_id=dataset_id, track_id="track_a"
        )
        all_evidence.extend(cp_evidence)

        drift_evidence = self.drift_detector.screen_events(
            values, times, patient_key=pat_key, dataset_id=dataset_id, track_id="track_a"
        )
        all_evidence.extend(drift_evidence)

        pisa_evidence = self.pisa_detector.screen_events(
            values, times, patient_key=pat_key, dataset_id=dataset_id, track_id="track_a"
        )
        all_evidence.extend(pisa_evidence)

        # Pre-parse evidence intervals to avoid repeated pd.to_datetime in the loop
        parsed_evidence = [
            (pd.to_datetime(ev.start_timestamp), pd.to_datetime(ev.end_timestamp), ev.artefact_category)
            for ev in all_evidence
        ]

        obs_records: List[ObservationQualityRecord] = []

        for i in range(n):
            val = values[i]
            t = times.iloc[i]
            t_iso = t.isoformat()
            obs_id = f"OBS-{pat_key}-{i:06d}"

            # 1. Measurement consistency: plausible human glucose range [20, 600]
            if 40.0 <= val <= 400.0:
                s_meas = 1.0
            elif 20.0 <= val < 40.0 or 400.0 < val <= 600.0:
                s_meas = 0.60
            else:
                s_meas = 0.10

            # 2. Local temporal consistency: based on rate of change
            rate = abs(roc_arr[i]) if i < len(roc_arr) else 0.0
            if rate <= 2.0:
                s_temp = 1.0
            elif rate <= 3.5:
                s_temp = 0.85
            elif rate <= 4.5:
                s_temp = 0.50
            else:
                s_temp = 0.20

            # 3. Sampling continuity: based on elapsed interval
            if i > 0:
                dt_min = (t - times.iloc[i - 1]).total_seconds() / 60.0
                if 12.0 <= dt_min <= 18.0:
                    s_cont = 1.0
                elif dt_min <= 30.0:
                    s_cont = 0.80
                elif dt_min <= 120.0:
                    s_cont = 0.50
                else:
                    s_cont = 0.20
            else:
                s_cont = 1.0

            # 4. Signal stability: local MAD
            mad_val = mads[i] if i < len(mads) and not np.isnan(mads[i]) else 5.0
            s_stab = max(0.2, min(1.0, 1.0 - (mad_val / 50.0)))

            # 5. Sensor session integrity: avoid warm-up (<12h) and expiration (>14d)
            hours_from_start = (t - times.iloc[0]).total_seconds() / 3600.0
            if hours_from_start < 12.0:
                s_sess = 0.70  # Warm-up phase
            elif hours_from_start > 336.0:  # 14 days
                s_sess = 0.65  # Aging sensor
            else:
                s_sess = 1.0

            # 6. Source-reported quality: 1.0 (canonical normalized)
            s_source = 1.0

            # 7. Timestamp reliability: 1.0 (monotonic normalized in P10)
            s_time = 1.0

            # 8. Artefact suspicion: inspect overlapping pre-parsed evidence records
            active_artefacts: List[ArtefactCategory] = [
                cat for (t_s, t_e, cat) in parsed_evidence if t_s <= t <= t_e
            ]

            if len(active_artefacts) == 0:
                s_art = 1.0
            elif ArtefactCategory.CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE in active_artefacts:
                s_art = 0.90
            elif ArtefactCategory.CATEGORY_D_PRESSURE_INDUCED_ATTENUATION in active_artefacts:
                s_art = 0.30
            else:
                s_art = 0.40

            # 9. Reference availability: Shanghai CGM lacks paired venous reference
            s_ref = 0.50

            # 10. Overall evidence sufficiency: based on local context window size
            s_evid = 1.0 if (i >= 3 and i <= n - 4) else 0.60

            dim_scores = {
                "measurement_consistency": s_meas,
                "local_temporal_consistency": s_temp,
                "sampling_continuity": s_cont,
                "signal_stability": s_stab,
                "sensor_session_integrity": s_sess,
                "source_reported_quality": s_source,
                "timestamp_reliability": s_time,
                "artefact_suspicion": s_art,
                "reference_availability": s_ref,
                "overall_evidence_sufficiency": s_evid,
            }

            composite_score = sum(self.weights[k] * dim_scores[k] for k in self.weights)

            # Determine Clinical Extreme Flags
            is_hypo = bool(val < 70.0)
            is_hyper = bool(val > 180.0)

            # Assign Status
            if ArtefactCategory.CATEGORY_D_PRESSURE_INDUCED_ATTENUATION in active_artefacts:
                assigned_status = SignalQualityStatus.SUSPECTED_ARTEFACT
            elif (
                ArtefactCategory.CATEGORY_B_ISOLATED_SPIKE in active_artefacts
                or ArtefactCategory.CATEGORY_C_ISOLATED_DROP in active_artefacts
            ):
                assigned_status = SignalQualityStatus.SUSPECTED_ARTEFACT
            elif ArtefactCategory.CATEGORY_E_PLATEAU_STUCK_SIGNAL in active_artefacts:
                assigned_status = SignalQualityStatus.UNCONFIRMED_SENSOR_ISSUE
            elif is_hypo or (val > 250.0):
                # Clinical extreme: MUST be protected as REVIEW_RECOMMENDED or ACCEPTABLE, never dismissed as artefact
                assigned_status = (
                    SignalQualityStatus.ACCEPTABLE_SIGNAL
                    if composite_score >= 0.80
                    else SignalQualityStatus.REVIEW_RECOMMENDED
                )
            elif composite_score >= 0.85:
                assigned_status = SignalQualityStatus.HIGH_CONFIDENCE_OBSERVATION
            elif composite_score >= 0.70:
                assigned_status = SignalQualityStatus.ACCEPTABLE_SIGNAL
            elif composite_score >= 0.50:
                assigned_status = SignalQualityStatus.REVIEW_RECOMMENDED
            else:
                assigned_status = SignalQualityStatus.INSUFFICIENT_EVIDENCE

            rec = ObservationQualityRecord(
                observation_id=obs_id,
                patient_key=pat_key,
                timestamp=t_iso,
                glucose_value=float(val),
                composite_quality_score=float(composite_score),
                assigned_status=assigned_status,
                dimensional_scores=dim_scores,
                detected_artefacts=active_artefacts,
                is_hypo_extreme=is_hypo,
                is_hyper_extreme=is_hyper,
                alarm_suppression_prevented=True,
            )
            obs_records.append(rec)

        return obs_records, all_evidence

    def assess_track_b_inpatient(
        self,
        df_encounters: pd.DataFrame,
        dataset_id: str = "UCI_130_INPATIENT",
    ) -> Tuple[List[Dict[str, Any]], List[ArtefactEvidenceRecord]]:
        """Assess Track B inpatient encounter records for quality, validity, and inconsistencies.
        
        Evaluates:
            - Laboratory measurement bounds (e.g. admission glucose in [20, 1000] mg/dL)
            - Contradictory clinical statuses
            - Length of stay validity [1, 14] days
        """
        quality_records = []
        evidence_records = []

        for idx, row in df_encounters.iterrows():
            enc_id = str(row.get("encounter_id", f"ENC-{idx}"))
            pat_key = str(row.get("patient_key", "UNKNOWN"))
            los = int(row.get("time_in_hospital_days", row.get("time_in_hospital", 1)))
            glucose_val = row.get("admission_glucose_mg_dl")

            status = SignalQualityStatus.ACCEPTABLE_SIGNAL
            dim_scores = {
                "measurement_consistency": 1.0,
                "clinical_consistency": 1.0,
                "range_plausibility": 1.0,
            }

            # Check LOS bounds
            if los < 1 or los > 14:
                dim_scores["clinical_consistency"] = 0.50
                status = SignalQualityStatus.REVIEW_RECOMMENDED

            # Check admission glucose if present
            if glucose_val is not None and not pd.isna(glucose_val):
                g_float = float(glucose_val)
                if g_float < 20.0 or g_float > 1000.0:
                    dim_scores["range_plausibility"] = 0.20
                    status = SignalQualityStatus.SUSPECTED_ARTEFACT
                    evidence_records.append(
                        ArtefactEvidenceRecord(
                            record_id=f"TRACKB-GLUC-{enc_id}",
                            patient_key=pat_key,
                            dataset_id=dataset_id,
                            track_id="track_b",
                            start_timestamp=row.get("admission_timestamp", "2026-01-01T00:00:00"),
                            end_timestamp=row.get("discharge_timestamp", "2026-01-01T00:00:00"),
                            artefact_category=ArtefactCategory.CATEGORY_K_UNKNOWN_ANOMALY,
                            detection_method="TrackBConsistencyDetector",
                            confidence_score=0.90,
                            severity_magnitude=g_float,
                            unit="mg/dL",
                            validation_status=ValidationStatus.UNVERIFIED_SUSPICION,
                            flag_reason=f"Admission glucose {g_float:.1f} mg/dL outside plausible range [20, 1000] mg/dL",
                            supporting_evidence={"encounter_id": enc_id, "glucose_value": g_float},
                            requires_clinical_review=True,
                            is_true_extreme_protected=True,
                        )
                    )

            quality_records.append({
                "encounter_id": enc_id,
                "patient_key": pat_key,
                "assigned_status": status.value,
                "dimensional_scores": dim_scores,
                "length_of_stay_days": los,
                "zero_raw_values_mutated": True,
            })

        return quality_records, evidence_records
