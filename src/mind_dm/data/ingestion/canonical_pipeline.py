"""MIND-DM: Canonical Ingestion Pipeline Orchestrator.

Orchestrates raw-to-canonical data transformation, dual representation,
5-tier medication semantics, decoupled 4-tier timestamps, biological boundary checks,
idempotent deduplication, atomic batch transactions, and quarantine routing.
"""

from datetime import datetime, timezone, timedelta
import hashlib
import json
import logging
from typing import Any, Dict, List, Optional, Set, Tuple
import uuid

from mind_dm.data.ingestion.models import (
    BatchIngestionSummary,
    CanonicalMedication,
    CanonicalObservation,
    DecoupledTimestamps,
    MedicationTier,
    ObservationType,
    QuarantineReasonCode,
    QuarantineRecord,
    RawRecord,
)
from mind_dm.data.ingestion.pii_scrubber import PIIScrubbingFormatter, scrub_payload


logger = logging.getLogger("mind_dm.ingestion")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(PIIScrubbingFormatter("%(asctime)s - [%(levelname)s] - %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


class CanonicalEventPipeline:
    """Core enterprise pipeline for clinical data ingestion with atomic transactions."""

    BIOLOGICAL_BOUNDS = {
        ObservationType.CGM_GLUCOSE: (10.0, 1500.0, "mg/dL"),
        ObservationType.LAB_FPG: (10.0, 1500.0, "mg/dL"),
        ObservationType.LAB_PPG: (10.0, 1500.0, "mg/dL"),
        ObservationType.LAB_HBA1C: (3.0, 25.0, "%"),
        ObservationType.LAB_CREATININE: (0.2, 25.0, "mg/dL"),
        ObservationType.LAB_CHOLESTEROL: (20.0, 1000.0, "mg/dL"),
        ObservationType.BP_SYSTOLIC: (40.0, 300.0, "mmHg"),
        ObservationType.BP_DIASTOLIC: (20.0, 200.0, "mmHg"),
        ObservationType.BMI: (10.0, 90.0, "kg/m^2"),
    }

    LOINC_MAP = {
        ObservationType.CGM_GLUCOSE: "2339-0",
        ObservationType.LAB_FPG: "1558-6",
        ObservationType.LAB_PPG: "1557-8",
        ObservationType.LAB_HBA1C: "4548-4",
        ObservationType.LAB_CREATININE: "2160-0",
        ObservationType.LAB_CHOLESTEROL: "2093-3",
        ObservationType.BP_SYSTOLIC: "8480-6",
        ObservationType.BP_DIASTOLIC: "8462-4",
        ObservationType.BMI: "39156-5",
    }

    def __init__(self) -> None:
        # Committed persistent storage
        self.observations: Dict[str, CanonicalObservation] = {}
        self.medications: Dict[str, CanonicalMedication] = {}
        self.quarantine: Dict[str, QuarantineRecord] = {}
        self.committed_idempotency_keys: Set[str] = set()
        self.batch_summaries: Dict[str, BatchIngestionSummary] = {}

    def compute_record_idempotency_key(self, record: RawRecord) -> str:
        """Generates deterministic SHA-256 idempotency key for a raw record."""
        raw_items_sorted = sorted((str(k), str(v)) for k, v in record.raw_payload.items())
        serialized = f"{record.source_system}:{record.patient_identifier}:{record.source_file}:{record.source_row_index}:{raw_items_sorted}"
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def compute_batch_checksum(self, records: List[RawRecord]) -> str:
        """Computes cryptographic SHA-256 checksum across all raw records in a batch."""
        hasher = hashlib.sha256()
        for rec in records:
            hasher.update(self.compute_record_idempotency_key(rec).encode("utf-8"))
        return hasher.hexdigest()

    def build_decoupled_timestamps(
        self,
        event_time_raw: Any,
        recorded_time_raw: Optional[Any] = None,
        ingestion_time: Optional[datetime] = None,
    ) -> DecoupledTimestamps:
        """Parses and validates 4-tier decoupled timestamps enforcing causality."""
        now_utc = ingestion_time or datetime.now(timezone.utc)
        
        # Effective time parsing
        if isinstance(event_time_raw, datetime):
            eff_dt = event_time_raw
        elif isinstance(event_time_raw, str):
            eff_dt = datetime.fromisoformat(event_time_raw.replace("Z", "+00:00"))
        else:
            eff_dt = now_utc

        if eff_dt.tzinfo is None:
            eff_dt = eff_dt.replace(tzinfo=timezone.utc)

        # Recorded time parsing
        if recorded_time_raw is None:
            rec_dt = eff_dt
        elif isinstance(recorded_time_raw, datetime):
            rec_dt = recorded_time_raw
        elif isinstance(recorded_time_raw, str):
            rec_dt = datetime.fromisoformat(recorded_time_raw.replace("Z", "+00:00"))
        else:
            rec_dt = eff_dt

        if rec_dt.tzinfo is None:
            rec_dt = rec_dt.replace(tzinfo=timezone.utc)

        # Enforce causality if recorded time was slightly prior to effective time due to system clocks
        if rec_dt < eff_dt:
            rec_dt = eff_dt

        # Gateway received time
        received_time = max(rec_dt, now_utc)

        # Clinician / Inference available time (processing latency: +10ms)
        available_time = received_time + timedelta(milliseconds=10)

        return DecoupledTimestamps(
            effective_time=eff_dt,
            recorded_time=rec_dt,
            received_time=received_time,
            available_time=available_time,
        )

    def ingest_batch(
        self,
        records: List[RawRecord],
        batch_id: Optional[str] = None,
        simulate_failure_at_index: Optional[int] = None,
    ) -> BatchIngestionSummary:
        """Ingests a batch of records atomically.
        
        If an unhandled exception or simulated failure occurs, the entire batch is rolled back.
        """
        b_id = batch_id or f"BATCH-{uuid.uuid4().hex[:12].upper()}"
        batch_checksum = self.compute_batch_checksum(records)

        # Transaction staging buffers
        staged_observations: List[CanonicalObservation] = []
        staged_medications: List[CanonicalMedication] = []
        staged_quarantine: List[QuarantineRecord] = []
        staged_keys: Set[str] = set()

        duplicate_count = 0
        source_file_label = records[0].source_file if records else "unknown"

        logger.info(f"Starting atomic batch ingestion: batch_id={b_id}, total_records={len(records)}")

        try:
            for idx, record in enumerate(records):
                if simulate_failure_at_index is not None and idx == simulate_failure_at_index:
                    raise RuntimeError(f"Simulated atomic batch failure at record index {idx}")

                idempotency_key = self.compute_record_idempotency_key(record)

                # Check for duplicate within current committed state or active staging
                if idempotency_key in self.committed_idempotency_keys or idempotency_key in staged_keys:
                    duplicate_count += 1
                    logger.debug(f"Skipping duplicate record: {idempotency_key[:8]} at row {record.source_row_index}")
                    continue

                staged_keys.add(idempotency_key)
                self._process_single_record(
                    record=record,
                    batch_id=b_id,
                    idempotency_key=idempotency_key,
                    staged_obs=staged_observations,
                    staged_meds=staged_medications,
                    staged_quar=staged_quarantine,
                )

            # Atomic commit of staged data
            for obs in staged_observations:
                self.observations[obs.observation_id] = obs
            for med in staged_medications:
                self.medications[med.medication_event_id] = med
            for quar in staged_quarantine:
                self.quarantine[quar.quarantine_id] = quar
            self.committed_idempotency_keys.update(staged_keys)

            summary = BatchIngestionSummary(
                batch_id=b_id,
                source_file=source_file_label,
                sha256_checksum=batch_checksum,
                total_records=len(records),
                canonical_observations_created=len(staged_observations),
                canonical_medications_created=len(staged_medications),
                quarantined_records_count=len(staged_quarantine),
                duplicate_records_skipped=duplicate_count,
                status="COMMITTED",
                created_at=datetime.now(timezone.utc),
            )
            self.batch_summaries[b_id] = summary
            logger.info(
                f"Batch {b_id} COMMITTED successfully: {len(staged_observations)} obs, "
                f"{len(staged_medications)} meds, {len(staged_quarantine)} quarantined, {duplicate_count} skipped."
            )
            return summary

        except Exception as exc:
            # Transaction rollback: discard all staged items
            logger.error(f"Batch {b_id} FAILED during processing: {str(exc)}. Executing complete atomic rollback.")
            failed_summary = BatchIngestionSummary(
                batch_id=b_id,
                source_file=source_file_label,
                sha256_checksum=batch_checksum,
                total_records=len(records),
                canonical_observations_created=0,
                canonical_medications_created=0,
                quarantined_records_count=0,
                duplicate_records_skipped=0,
                status="ROLLED_BACK",
                created_at=datetime.now(timezone.utc),
            )
            self.batch_summaries[b_id] = failed_summary
            raise

    def rollback_batch(self, batch_id: str) -> bool:
        """Explicitly rolls back a committed batch, purging all associated entities."""
        if batch_id not in self.batch_summaries:
            logger.warning(f"Batch {batch_id} not found in summary registry.")
            return False

        logger.warning(f"Rolling back committed batch {batch_id}...")
        obs_to_delete = [k for k, v in self.observations.items() if v.batch_id == batch_id]
        for k in obs_to_delete:
            del self.observations[k]

        meds_to_delete = [k for k, v in self.medications.items() if v.batch_id == batch_id]
        for k in meds_to_delete:
            del self.medications[k]

        quar_to_delete = [k for k, v in self.quarantine.items() if v.batch_id == batch_id]
        for k in quar_to_delete:
            del self.quarantine[k]

        summary = self.batch_summaries[batch_id]
        updated_summary = BatchIngestionSummary(
            batch_id=summary.batch_id,
            source_file=summary.source_file,
            sha256_checksum=summary.sha256_checksum,
            total_records=summary.total_records,
            canonical_observations_created=0,
            canonical_medications_created=0,
            quarantined_records_count=0,
            duplicate_records_skipped=summary.duplicate_records_skipped,
            status="ROLLED_BACK",
            created_at=datetime.now(timezone.utc),
        )
        self.batch_summaries[batch_id] = updated_summary
        logger.info(f"Batch {batch_id} successfully rolled back. Removed {len(obs_to_delete)} obs, {len(meds_to_delete)} meds, {len(quar_to_delete)} quar.")
        return True

    def _process_single_record(
        self,
        record: RawRecord,
        batch_id: str,
        idempotency_key: str,
        staged_obs: List[CanonicalObservation],
        staged_meds: List[CanonicalMedication],
        staged_quar: List[QuarantineRecord],
    ) -> None:
        """Routes a single raw record to observation, medication, or quarantine."""
        payload = record.raw_payload
        record_type = payload.get("type", "").upper()

        # Decouple timestamps
        event_time_raw = payload.get("timestamp") or payload.get("time") or payload.get("date")
        if not event_time_raw:
            self._route_to_quarantine(
                record=record,
                batch_id=batch_id,
                reason=QuarantineReasonCode.CORRUPTED_TIMESTAMP,
                msg="Missing mandatory timestamp or date field in record payload",
                staged_quar=staged_quar,
            )
            return

        try:
            timestamps = self.build_decoupled_timestamps(
                event_time_raw=event_time_raw,
                recorded_time_raw=payload.get("recorded_time"),
            )
        except Exception as e:
            self._route_to_quarantine(
                record=record,
                batch_id=batch_id,
                reason=QuarantineReasonCode.CORRUPTED_TIMESTAMP,
                msg=f"Failed to parse timestamp '{event_time_raw}': {str(e)}",
                staged_quar=staged_quar,
            )
            return

        # Route to medication if medication attributes present
        if record_type == "MEDICATION" or "medication_name" in payload or "drug_name" in payload:
            self._process_medication(record, payload, timestamps, batch_id, idempotency_key, staged_meds, staged_quar)
            return

        # Route to observation by default
        self._process_observation(record, payload, timestamps, batch_id, idempotency_key, staged_obs, staged_quar)

    def _process_observation(
        self,
        record: RawRecord,
        payload: Dict[str, Any],
        timestamps: DecoupledTimestamps,
        batch_id: str,
        idempotency_key: str,
        staged_obs: List[CanonicalObservation],
        staged_quar: List[QuarantineRecord],
    ) -> None:
        obs_type_str = str(payload.get("observation_type") or payload.get("metric") or payload.get("type", "")).upper()
        
        try:
            obs_type = ObservationType[obs_type_str]
        except KeyError:
            # Check if it's CGM glucose
            if "glucose" in obs_type_str or "cgm" in obs_type_str or "glucose_value" in payload:
                obs_type = ObservationType.CGM_GLUCOSE
            elif "hba1c" in obs_type_str or "a1c" in obs_type_str:
                obs_type = ObservationType.LAB_HBA1C
            elif "creatinine" in obs_type_str:
                obs_type = ObservationType.LAB_CREATININE
            elif "systolic" in obs_type_str:
                obs_type = ObservationType.BP_SYSTOLIC
            elif "diastolic" in obs_type_str:
                obs_type = ObservationType.BP_DIASTOLIC
            else:
                self._route_to_quarantine(
                    record=record,
                    batch_id=batch_id,
                    reason=QuarantineReasonCode.UNRESOLVED_VOCABULARY,
                    msg=f"Unrecognized observation type: '{obs_type_str}'",
                    staged_quar=staged_quar,
                )
                return

        raw_val = payload.get("value") if payload.get("value") is not None else payload.get("glucose_value")
        if raw_val is None:
            self._route_to_quarantine(
                record=record,
                batch_id=batch_id,
                reason=QuarantineReasonCode.MISSING_MANDATORY_FIELD,
                msg="Observation record has null or missing value",
                staged_quar=staged_quar,
            )
            return

        raw_val_str = str(raw_val).strip()
        raw_unit = str(payload.get("unit", "")).strip() or None

        # Check for qualitative strings (<0.1, Hemolyzed, QNS, Inconclusive)
        try:
            numeric_val = float(raw_val_str)
        except ValueError:
            self._route_to_quarantine(
                record=record,
                batch_id=batch_id,
                reason=QuarantineReasonCode.QUALITATIVE_NON_NUMERIC,
                msg=f"Qualitative non-numeric lab string '{raw_val_str}' cannot be coerced to float",
                staged_quar=staged_quar,
            )
            return

        # Perform unit conversions to standard metric unit
        canonical_val, canonical_unit = self._harmonize_units(obs_type, numeric_val, raw_unit)
        if canonical_val is None:
            self._route_to_quarantine(
                record=record,
                batch_id=batch_id,
                reason=QuarantineReasonCode.UNRECOGNIZED_UNIT,
                msg=f"Unsupported or unresolvable unit '{raw_unit}' for observation type {obs_type.value}",
                staged_quar=staged_quar,
            )
            return

        # Physiological bounds check
        min_b, max_b, expected_unit = self.BIOLOGICAL_BOUNDS[obs_type]
        if not (min_b <= canonical_val <= max_b):
            self._route_to_quarantine(
                record=record,
                batch_id=batch_id,
                reason=QuarantineReasonCode.PHYSIOLOGICAL_OUT_OF_BOUNDS,
                msg=(
                    f"Value {canonical_val:.2f} {canonical_unit} violates biological bounds "
                    f"[{min_b:.1f}, {max_b:.1f}] for {obs_type.value}"
                ),
                staged_quar=staged_quar,
            )
            return

        obs_id = f"OBS-{idempotency_key[:16].upper()}"
        loinc = self.LOINC_MAP.get(obs_type)

        canonical_obs = CanonicalObservation(
            observation_id=obs_id,
            patient_id=record.patient_identifier,
            loinc_code=loinc,
            observation_type=obs_type,
            timestamps=timestamps,
            raw_value=raw_val_str,
            raw_unit=raw_unit,
            canonical_value=canonical_val,
            canonical_unit=canonical_unit,
            source_system=record.source_system,
            provenance_hash=idempotency_key,
            batch_id=batch_id,
        )
        staged_obs.append(canonical_obs)

    def _process_medication(
        self,
        record: RawRecord,
        payload: Dict[str, Any],
        timestamps: DecoupledTimestamps,
        batch_id: str,
        idempotency_key: str,
        staged_meds: List[CanonicalMedication],
        staged_quar: List[QuarantineRecord],
    ) -> None:
        med_name = str(payload.get("medication_name") or payload.get("drug_name") or "").strip()
        if not med_name:
            self._route_to_quarantine(
                record=record,
                batch_id=batch_id,
                reason=QuarantineReasonCode.MISSING_MANDATORY_FIELD,
                msg="Medication record missing medication name",
                staged_quar=staged_quar,
            )
            return

        # 5-Tier Semantic Mapping
        tier_str = str(payload.get("medication_tier") or payload.get("action_type") or "1_PRESCRIPTION").upper()
        if "5" in tier_str or "INGESTION" in tier_str:
            tier = MedicationTier.TIER_5_VERIFIED_INGESTION
        elif "4" in tier_str or "SELF_REPORT" in tier_str or "PATIENT" in tier_str:
            tier = MedicationTier.TIER_4_SELF_REPORT
        elif "3" in tier_str or "ADMIN" in tier_str or "NURSE" in tier_str:
            tier = MedicationTier.TIER_3_ADMINISTRATION
        elif "2" in tier_str or "DISPENS" in tier_str or "PHARMACY" in tier_str:
            tier = MedicationTier.TIER_2_DISPENSING
        else:
            tier = MedicationTier.TIER_1_PRESCRIPTION

        raw_dose = payload.get("dose") or payload.get("dosage")
        raw_dose_str = str(raw_dose).strip() if raw_dose is not None else None
        
        canonical_dose = None
        if raw_dose_str:
            try:
                # Strip non-numeric suffixes if e.g. "500mg"
                numeric_part = "".join(c for c in raw_dose_str if c.isdigit() or c == ".")
                if numeric_part:
                    canonical_dose = float(numeric_part)
            except ValueError:
                canonical_dose = None

        rxnorm = payload.get("rxnorm_cui")
        dose_unit = payload.get("dose_unit", "mg")

        med_id = f"MED-{idempotency_key[:16].upper()}"

        canonical_med = CanonicalMedication(
            medication_event_id=med_id,
            patient_id=record.patient_identifier,
            rxnorm_cui=rxnorm,
            medication_name=med_name,
            medication_tier=tier,
            timestamps=timestamps,
            raw_dose=raw_dose_str,
            canonical_dose=canonical_dose,
            canonical_dose_unit=dose_unit,
            frequency=payload.get("frequency"),
            source_system=record.source_system,
            provenance_hash=idempotency_key,
            batch_id=batch_id,
        )
        staged_meds.append(canonical_med)

    def _harmonize_units(
        self,
        obs_type: ObservationType,
        val: float,
        raw_unit: Optional[str],
    ) -> Tuple[Optional[float], Optional[str]]:
        """Harmonizes raw units to canonical standard clinical units."""
        unit_clean = str(raw_unit).lower().strip() if raw_unit else ""

        if obs_type in (ObservationType.CGM_GLUCOSE, ObservationType.LAB_FPG, ObservationType.LAB_PPG):
            if unit_clean in ("mmol/l", "mmol/litre", "mmol"):
                return round(val * 18.0182, 2), "mg/dL"
            elif unit_clean in ("mg/dl", "mg/100ml", "mg%", ""):
                return round(val, 2), "mg/dL"
            else:
                return None, None

        if obs_type == ObservationType.LAB_HBA1C:
            if unit_clean in ("%", "percentage", "percent", ""):
                return round(val, 2), "%"
            elif unit_clean in ("mmol/mol",):
                # IFCC to NGSP formula: (0.09148 * mmol/mol) + 2.152
                return round((0.09148 * val) + 2.152, 2), "%"
            else:
                return None, None

        if obs_type == ObservationType.LAB_CREATININE:
            if unit_clean in ("umol/l", "µmol/l", "umol"):
                return round(val / 88.4, 2), "mg/dL"
            elif unit_clean in ("mg/dl", ""):
                return round(val, 2), "mg/dL"
            else:
                return None, None

        if obs_type == ObservationType.LAB_CHOLESTEROL:
            if unit_clean in ("mmol/l", "mmol"):
                return round(val * 38.67, 2), "mg/dL"
            elif unit_clean in ("mg/dl", ""):
                return round(val, 2), "mg/dL"
            else:
                return None, None

        if obs_type in (ObservationType.BP_SYSTOLIC, ObservationType.BP_DIASTOLIC):
            if unit_clean in ("mmhg", "mm_hg", ""):
                return round(val, 1), "mmHg"
            else:
                return None, None

        if obs_type == ObservationType.BMI:
            return round(val, 2), "kg/m^2"

        return None, None

    def _route_to_quarantine(
        self,
        record: RawRecord,
        batch_id: str,
        reason: QuarantineReasonCode,
        msg: str,
        staged_quar: List[QuarantineRecord],
    ) -> None:
        """Securely logs and routes rejected records to quarantine without losing raw source data."""
        quar_id = f"QUAR-{uuid.uuid4().hex[:12].upper()}"
        scrubbed_data = scrub_payload(record.raw_payload)

        quar_rec = QuarantineRecord(
            quarantine_id=quar_id,
            patient_id=record.patient_identifier,
            source_system=record.source_system,
            source_file=record.source_file,
            source_row_index=record.source_row_index,
            reason_code=reason,
            diagnostic_message=msg,
            scrubbed_raw_data=scrubbed_data,
            quarantine_timestamp=datetime.now(timezone.utc),
            batch_id=batch_id,
        )
        staged_quar.append(quar_rec)
        logger.warning(
            f"Record QUARANTINED: id={quar_id}, reason={reason.value}, row={record.source_row_index}, msg='{msg}'"
        )
