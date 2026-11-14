"""MIND-DM Medication Ledger Service.

Implements the Canonical Medication Event Ledger, Evidence Taxonomy Mapping,
Anti-Prescription-as-Ingestion Invariant (BR-MED-001), Deterministic
Idempotent CSV/XLSX Batch Ingestion (BR-MED-002), and Zero-Silent-Drop
Quarantine Management (BR-MED-003).
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import re
from typing import Any, Dict, List, Optional, Tuple
import uuid

from mind_dm.core.logging import logger
from mind_dm.medications.models import (
    DecoupledTimestamps,
    FieldMappingConfig,
    ImportJobResponse,
    ImportPreviewResponse,
    ImportStatus,
    MedicationEventCreate,
    MedicationEventResponse,
    MedicationEventType,
    MedicationEvidenceTier,
    PatientMedicationLedgerResponse,
    QuarantineReason,
    QuarantineStatus,
    QuarantinedRecordResponse,
)
from mind_dm.security.audit import audit_ledger


# Map 8-class evidence taxonomy to 5-tier semantic hierarchy (ADR-005, ADR-023)
EVENT_TYPE_TO_TIER_MAP: Dict[MedicationEventType, MedicationEvidenceTier] = {
    MedicationEventType.PRESCRIPTION_ORDER: MedicationEvidenceTier.TIER_1_PRESCRIPTION,
    MedicationEventType.REGIMEN_START: MedicationEvidenceTier.TIER_1_PRESCRIPTION,
    MedicationEventType.DOSE_CHANGE: MedicationEvidenceTier.TIER_1_PRESCRIPTION,
    MedicationEventType.DISCONTINUATION: MedicationEvidenceTier.TIER_1_PRESCRIPTION,
    MedicationEventType.DISPENSING: MedicationEvidenceTier.TIER_2_DISPENSING,
    MedicationEventType.ADMINISTRATION: MedicationEvidenceTier.TIER_3_ADMINISTRATION,
    MedicationEventType.SELF_REPORT: MedicationEvidenceTier.TIER_4_SELF_REPORT,
    MedicationEventType.ADHERENCE_INSTRUMENT: MedicationEvidenceTier.TIER_4_SELF_REPORT,
}


def compute_event_idempotency_key(
    tenant_id: str,
    patient_id: str,
    medication_name: str,
    event_type: str,
    effective_time_str: str,
    dose_val: Optional[float],
) -> str:
    """Generate deterministic SHA-256 idempotency key for medication event."""
    normalized_token = (
        f"{tenant_id.strip()}:"
        f"{patient_id.strip().upper()}:"
        f"{medication_name.strip().lower()}:"
        f"{event_type.strip().upper()}:"
        f"{effective_time_str.strip()}:"
        f"{dose_val or 0.0:.2f}"
    )
    return hashlib.sha256(normalized_token.encode("utf-8")).hexdigest()


class MedicationLedgerService:
    """High-reliability service managing patient medication ledgers, imports, and quarantine."""

    def __init__(self) -> None:
        # In-memory storage: tenant_id -> patient_id -> List[MedicationEventResponse]
        self._patient_ledgers: Dict[str, Dict[str, List[MedicationEventResponse]]] = {}
        # tenant_id:idempotency_key -> event_id
        self._idempotency_index: Dict[str, str] = {}
        # job_id -> ImportJobResponse
        self._import_jobs: Dict[str, ImportJobResponse] = {}
        # quarantine_id -> QuarantinedRecordResponse
        self._quarantined_records: Dict[str, QuarantinedRecordResponse] = {}

    def record_medication_event(
        self,
        tenant_id: str,
        event_data: MedicationEventCreate,
        operator_user_id: str,
        import_job_id: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ) -> MedicationEventResponse:
        """Record an individual medication event into the patient ledger with strict governance."""
        now = datetime.now(timezone.utc)
        effective = (
            event_data.effective_time.replace(tzinfo=timezone.utc)
            if event_data.effective_time.tzinfo is None
            else event_data.effective_time
        )
        recorded = (
            event_data.recorded_time.replace(tzinfo=timezone.utc)
            if event_data.recorded_time and event_data.recorded_time.tzinfo is None
            else (event_data.recorded_time or effective)
        )

        idempotency_key = compute_event_idempotency_key(
            tenant_id=tenant_id,
            patient_id=event_data.patient_id,
            medication_name=event_data.medication_name,
            event_type=event_data.event_type.value,
            effective_time_str=effective.isoformat(),
            dose_val=event_data.dose,
        )

        index_key = f"{tenant_id}:{idempotency_key}"
        if index_key in self._idempotency_index:
            # Idempotency return: find existing event
            existing_id = self._idempotency_index[index_key]
            for ev in self._patient_ledgers.get(tenant_id, {}).get(event_data.patient_id, []):
                if ev.event_id == existing_id:
                    return ev

        event_id = f"med-ev-{uuid.uuid4().hex[:12]}"
        evidence_tier = EVENT_TYPE_TO_TIER_MAP.get(
            event_data.event_type, MedicationEvidenceTier.TIER_1_PRESCRIPTION
        )

        # Invariant: Never derive or infer ingestion from prescription or dispensing (BR-MED-001)
        is_inferred_ingestion = False

        # Determine active status: DISCONTINUATION deactivates; ORDERS and STARTS activate
        is_active = event_data.event_type != MedicationEventType.DISCONTINUATION

        # If this is a discontinuation, deactivate previous active entries for same drug
        if event_data.event_type == MedicationEventType.DISCONTINUATION:
            for past_event in self._patient_ledgers.get(tenant_id, {}).get(event_data.patient_id, []):
                if past_event.medication_name.lower() == event_data.medication_name.lower():
                    past_event.is_active = False

        # Construct Decoupled 4-Tier Timestamps
        timestamps = DecoupledTimestamps(
            effective_time=effective,
            recorded_time=recorded,
            received_time=now,
            available_time=now,
        )

        # Provenance hash
        prov_payload = (
            f"{event_id}|{tenant_id}|{event_data.patient_id}|"
            f"{event_data.medication_name}|{event_data.event_type.value}|"
            f"{effective.isoformat()}|{event_data.dose}|{event_data.source_system}"
        )
        provenance_hash = hashlib.sha256(prov_payload.encode("utf-8")).hexdigest()

        event = MedicationEventResponse(
            event_id=event_id,
            patient_id=event_data.patient_id,
            tenant_id=tenant_id,
            medication_name=event_data.medication_name.strip(),
            brand_name=event_data.brand_name.strip() if event_data.brand_name else None,
            rxnorm_cui=event_data.rxnorm_cui,
            atc_code=event_data.atc_code,
            drug_class=event_data.drug_class,
            event_type=event_data.event_type,
            evidence_tier=evidence_tier,
            timestamps=timestamps,
            dose=event_data.dose,
            dose_unit=event_data.dose_unit,
            frequency=event_data.frequency,
            route=event_data.route,
            duration_days=event_data.duration_days,
            source_system=event_data.source_system,
            prescriber_name=event_data.prescriber_name,
            prescriber_reg_no=event_data.prescriber_reg_no,
            reason_for_change=event_data.reason_for_change,
            is_active=is_active,
            is_inferred_ingestion=is_inferred_ingestion,
            confidence_score=event_data.confidence_score,
            provenance_hash=provenance_hash,
            import_job_id=import_job_id,
            idempotency_key=idempotency_key,
            created_at=now,
            is_diagnostic=False,
        )

        # Persist to ledger
        if tenant_id not in self._patient_ledgers:
            self._patient_ledgers[tenant_id] = {}
        if event_data.patient_id not in self._patient_ledgers[tenant_id]:
            self._patient_ledgers[tenant_id][event_data.patient_id] = []

        self._patient_ledgers[tenant_id][event_data.patient_id].append(event)
        self._idempotency_index[index_key] = event_id

        # Audit ledger log
        audit_ledger.record_event(
            tenant_id=tenant_id,
            user_id=operator_user_id,
            action="MEDICATION_EVENT_RECORDED",
            resource_type="MedicationEvent",
            resource_id=event_id,
            details={
                "patient_id": event_data.patient_id,
                "medication_name": event.medication_name,
                "event_type": event.event_type.value,
                "evidence_tier": event.evidence_tier.value,
                "is_inferred_ingestion": False,
            },
            correlation_id=correlation_id,
        )

        return event

    def get_patient_medications(
        self,
        tenant_id: str,
        patient_id: str,
        active_only: bool = False,
    ) -> PatientMedicationLedgerResponse:
        """Fetch chronological medication event ledger for a given patient."""
        all_events = self._patient_ledgers.get(tenant_id, {}).get(patient_id, [])
        # Chronological sorting by effective_time desc
        sorted_events = sorted(
            all_events,
            key=lambda e: e.timestamps.effective_time,
            reverse=True,
        )
        if active_only:
            filtered_events = [e for e in sorted_events if e.is_active]
        else:
            filtered_events = sorted_events

        active_count = sum(1 for e in all_events if e.is_active)

        return PatientMedicationLedgerResponse(
            patient_id=patient_id,
            tenant_id=tenant_id,
            total_events=len(filtered_events),
            active_regimens_count=active_count,
            events=filtered_events,
            is_diagnostic=False,
        )

    def preview_import_csv(
        self,
        tenant_id: str,
        csv_content: str,
        filename: str,
        custom_mapping: Optional[FieldMappingConfig] = None,
    ) -> ImportPreviewResponse:
        """Analyze CSV content, validate rows, compute preview statistics, and propose mappings."""
        file_hash = hashlib.sha256(csv_content.encode("utf-8")).hexdigest()
        reader = csv.DictReader(io.StringIO(csv_content))
        detected_columns = [c.strip() for c in (reader.fieldnames or [])]

        mapping = custom_mapping or self._auto_detect_mapping(detected_columns)

        valid_rows: List[Dict[str, Any]] = []
        duplicate_rows_count = 0
        quarantine_rows: List[Dict[str, Any]] = []
        seen_keys_in_batch = set()

        for idx, row in enumerate(reader, start=1):
            parsed, err_reason, err_msg = self._validate_and_parse_row(row, mapping)
            if err_reason:
                quarantine_rows.append({
                    "row_index": idx,
                    "raw_data": row,
                    "reason_code": err_reason.value,
                    "error": err_msg,
                })
            else:
                assert parsed is not None
                idemp_key = compute_event_idempotency_key(
                    tenant_id=tenant_id,
                    patient_id=parsed["patient_id"],
                    medication_name=parsed["medication_name"],
                    event_type=parsed["event_type"],
                    effective_time_str=parsed["effective_time"].isoformat(),
                    dose_val=parsed.get("dose"),
                )
                index_key = f"{tenant_id}:{idemp_key}"
                if index_key in self._idempotency_index or idemp_key in seen_keys_in_batch:
                    duplicate_rows_count += 1
                else:
                    seen_keys_in_batch.add(idemp_key)
                    valid_rows.append({
                        "row_index": idx,
                        "data": parsed,
                    })

        total_rows = len(valid_rows) + duplicate_rows_count + len(quarantine_rows)

        return ImportPreviewResponse(
            filename=filename,
            file_hash_sha256=file_hash,
            detected_columns=detected_columns,
            suggested_mapping=mapping,
            total_rows_detected=total_rows,
            valid_rows_count=len(valid_rows),
            duplicate_rows_count=duplicate_rows_count,
            quarantine_rows_count=len(quarantine_rows),
            sample_valid_rows=[r["data"] for r in valid_rows[:5]],
            sample_quarantine_rows=quarantine_rows[:5],
            is_diagnostic=False,
        )

    def execute_import_csv(
        self,
        tenant_id: str,
        csv_content: str,
        filename: str,
        operator_user_id: str,
        idempotency_key: Optional[str] = None,
        field_mapping: Optional[FieldMappingConfig] = None,
        correlation_id: Optional[str] = None,
    ) -> ImportJobResponse:
        """Execute batch import with idempotent deduplication and zero-silent-drop quarantine."""
        file_hash = hashlib.sha256(csv_content.encode("utf-8")).hexdigest()
        job_id = f"job-{uuid.uuid4().hex[:10]}"
        final_idempotency_key = idempotency_key or f"import-batch-{file_hash[:16]}"

        # Check if this batch idempotency key was already completed
        for past_job in self._import_jobs.values():
            if past_job.tenant_id == tenant_id and past_job.idempotency_key == final_idempotency_key:
                logger.info(f"Idempotent import match for job {past_job.job_id}")
                return past_job

        reader = csv.DictReader(io.StringIO(csv_content))
        detected_columns = [c.strip() for c in (reader.fieldnames or [])]
        mapping = field_mapping or self._auto_detect_mapping(detected_columns)

        now = datetime.now(timezone.utc)
        imported_count = 0
        duplicate_count = 0
        quarantine_records: List[QuarantinedRecordResponse] = []
        seen_keys_in_batch = set()

        for idx, row in enumerate(reader, start=1):
            parsed, err_reason, err_msg = self._validate_and_parse_row(row, mapping)
            if err_reason:
                q_id = f"quar-{uuid.uuid4().hex[:10]}"
                q_rec = QuarantinedRecordResponse(
                    quarantine_id=q_id,
                    job_id=job_id,
                    row_index=idx,
                    patient_identifier=row.get(mapping.patient_id_column),
                    raw_payload=dict(row),
                    reason_code=err_reason,
                    diagnostic_message=err_msg or "Unknown schema error",
                    status=QuarantineStatus.PENDING_REVIEW,
                    created_at=now,
                )
                quarantine_records.append(q_rec)
                self._quarantined_records[q_id] = q_rec
            else:
                assert parsed is not None
                idemp_key = compute_event_idempotency_key(
                    tenant_id=tenant_id,
                    patient_id=parsed["patient_id"],
                    medication_name=parsed["medication_name"],
                    event_type=parsed["event_type"],
                    effective_time_str=parsed["effective_time"].isoformat(),
                    dose_val=parsed.get("dose"),
                )
                index_key = f"{tenant_id}:{idemp_key}"

                if index_key in self._idempotency_index or idemp_key in seen_keys_in_batch:
                    duplicate_count += 1
                else:
                    seen_keys_in_batch.add(idemp_key)
                    # Create medication event
                    event_create = MedicationEventCreate(
                        patient_id=parsed["patient_id"],
                        medication_name=parsed["medication_name"],
                        brand_name=parsed.get("brand_name"),
                        event_type=MedicationEventType(parsed["event_type"]),
                        effective_time=parsed["effective_time"],
                        dose=parsed.get("dose"),
                        dose_unit=parsed.get("dose_unit", "mg"),
                        frequency=parsed.get("frequency"),
                        route=parsed.get("route", "ORAL"),
                        source_system=parsed.get("source_system", "CSV_IMPORT"),
                    )
                    self.record_medication_event(
                        tenant_id=tenant_id,
                        event_data=event_create,
                        operator_user_id=operator_user_id,
                        import_job_id=job_id,
                        correlation_id=correlation_id,
                    )
                    imported_count += 1

        total_rows = imported_count + duplicate_count + len(quarantine_records)
        job_status = (
            ImportStatus.COMPLETED
            if len(quarantine_records) == 0
            else ImportStatus.PARTIALLY_QUARANTINED
        )

        job_response = ImportJobResponse(
            job_id=job_id,
            tenant_id=tenant_id,
            filename=filename,
            file_hash_sha256=file_hash,
            idempotency_key=final_idempotency_key,
            status=job_status,
            total_rows=total_rows,
            imported_count=imported_count,
            duplicate_count=duplicate_count,
            quarantined_count=len(quarantine_records),
            quarantined_records=quarantine_records,
            created_by=operator_user_id,
            created_at=now,
            completed_at=datetime.now(timezone.utc),
            is_diagnostic=False,
        )

        self._import_jobs[job_id] = job_response

        # Log audit entry
        audit_ledger.record_event(
            tenant_id=tenant_id,
            user_id=operator_user_id,
            action="MEDICATION_IMPORT_BATCH_COMPLETED",
            resource_type="ImportJob",
            resource_id=job_id,
            details={
                "filename": filename,
                "total_rows": total_rows,
                "imported_count": imported_count,
                "duplicate_count": duplicate_count,
                "quarantined_count": len(quarantine_records),
                "status": job_status.value,
            },
            correlation_id=correlation_id,
        )

        return job_response

    def reconcile_quarantine_record(
        self,
        tenant_id: str,
        quarantine_id: str,
        action: str,  # 'RECONCILE' or 'DISMISS'
        operator_user_id: str,
        resolution_note: str,
        corrected_event: Optional[MedicationEventCreate] = None,
        correlation_id: Optional[str] = None,
    ) -> QuarantinedRecordResponse:
        """Resolve a quarantined record by re-ingesting with corrections or dismissing."""
        record = self._quarantined_records.get(quarantine_id)
        if not record:
            raise ValueError(f"Quarantine record '{quarantine_id}' not found")

        now = datetime.now(timezone.utc)

        if action.upper() == "RECONCILE":
            if not corrected_event:
                raise ValueError("Corrected medication event data must be provided for reconciliation")
            # Ingest corrected event
            self.record_medication_event(
                tenant_id=tenant_id,
                event_data=corrected_event,
                operator_user_id=operator_user_id,
                import_job_id=record.job_id,
                correlation_id=correlation_id,
            )
            updated_record = QuarantinedRecordResponse(
                quarantine_id=record.quarantine_id,
                job_id=record.job_id,
                row_index=record.row_index,
                patient_identifier=record.patient_identifier,
                raw_payload=record.raw_payload,
                reason_code=record.reason_code,
                diagnostic_message=record.diagnostic_message,
                status=QuarantineStatus.RECONCILED,
                reconciled_by=operator_user_id,
                reconciled_at=now,
                resolution_note=resolution_note,
                created_at=record.created_at,
            )
        else:
            updated_record = QuarantinedRecordResponse(
                quarantine_id=record.quarantine_id,
                job_id=record.job_id,
                row_index=record.row_index,
                patient_identifier=record.patient_identifier,
                raw_payload=record.raw_payload,
                reason_code=record.reason_code,
                diagnostic_message=record.diagnostic_message,
                status=QuarantineStatus.DISMISSED,
                reconciled_by=operator_user_id,
                reconciled_at=now,
                resolution_note=resolution_note,
                created_at=record.created_at,
            )

        self._quarantined_records[quarantine_id] = updated_record

        # Audit ledger record
        audit_ledger.record_event(
            tenant_id=tenant_id,
            user_id=operator_user_id,
            action=f"MEDICATION_QUARANTINE_{action.upper()}",
            resource_type="QuarantineRecord",
            resource_id=quarantine_id,
            details={
                "action": action.upper(),
                "resolution_note": resolution_note,
                "original_reason": record.reason_code.value,
            },
            correlation_id=correlation_id,
        )

        return updated_record

    def get_import_job(self, tenant_id: str, job_id: str) -> Optional[ImportJobResponse]:
        """Fetch import job details."""
        job = self._import_jobs.get(job_id)
        if job and job.tenant_id == tenant_id:
            return job
        return None

    def list_import_jobs(self, tenant_id: str) -> List[ImportJobResponse]:
        """List all import jobs for tenant."""
        return [job for job in self._import_jobs.values() if job.tenant_id == tenant_id]

    def _auto_detect_mapping(self, columns: List[str]) -> FieldMappingConfig:
        """Infer best column mapping using standard clinical alias patterns."""
        norm_cols = {col.lower().replace(" ", "_").replace("-", "_"): col for col in columns}

        def find_best(aliases: List[str], default_val: str) -> str:
            for alias in aliases:
                if alias in norm_cols:
                    return norm_cols[alias]
            return default_val

        return FieldMappingConfig(
            patient_id_column=find_best(
                ["patient_id", "patientid", "uhid", "mrn", "patient", "pid"], "patient_id"
            ),
            medication_name_column=find_best(
                ["medication_name", "medication", "drug_name", "drug", "medicine", "rx"],
                "medication_name",
            ),
            event_type_column=find_best(
                ["event_type", "type", "action", "tier", "event", "status"], "event_type"
            ),
            effective_date_column=find_best(
                ["effective_date", "date", "effective_time", "order_date", "start_date", "timestamp"],
                "effective_date",
            ),
            dose_column=find_best(["dose", "dosage", "amount", "strength"], "dose"),
            dose_unit_column=find_best(["dose_unit", "unit", "units"], "dose_unit"),
            frequency_column=find_best(["frequency", "freq", "schedule", "sig"], "frequency"),
            route_column=find_best(["route", "administration_route"], "route"),
            source_system_column=find_best(["source_system", "source", "system", "clinic"], "source_system"),
            brand_name_column=find_best(["brand_name", "brand"], "brand_name"),
        )

    def _validate_and_parse_row(
        self,
        row: Dict[str, str],
        mapping: FieldMappingConfig,
    ) -> Tuple[Optional[Dict[str, Any]], Optional[QuarantineReason], Optional[str]]:
        """Validate an individual CSV row against canonical constraints."""
        patient_id = (row.get(mapping.patient_id_column) or "").strip()
        if not patient_id:
            return None, QuarantineReason.MISSING_PATIENT_ID, f"Missing patient identifier in '{mapping.patient_id_column}'"

        med_name = (row.get(mapping.medication_name_column) or "").strip()
        if not med_name or len(med_name) < 2:
            return None, QuarantineReason.MISSING_MEDICATION_NAME, f"Missing or empty medication name in '{mapping.medication_name_column}'"

        raw_event_type = (row.get(mapping.event_type_column) or "").strip().upper()
        # Normalization heuristics
        matched_event_type = None
        for et in MedicationEventType:
            if raw_event_type == et.value or raw_event_type in et.value:
                matched_event_type = et
                break

        # Fallback aliases
        if not matched_event_type:
            if raw_event_type in ("ORDER", "PRESCRIBED", "RX", "PRESCRIPTION"):
                matched_event_type = MedicationEventType.PRESCRIPTION_ORDER
            elif raw_event_type in ("START", "INITIATED"):
                matched_event_type = MedicationEventType.REGIMEN_START
            elif raw_event_type in ("DISPENSE", "FILLED", "REFILL"):
                matched_event_type = MedicationEventType.DISPENSING
            elif raw_event_type in ("STOP", "DISCONTINUED", "DEPRESCRIBED"):
                matched_event_type = MedicationEventType.DISCONTINUATION
            elif raw_event_type in ("ADMINISTERED", "INTAKE"):
                matched_event_type = MedicationEventType.ADMINISTRATION
            elif raw_event_type in ("SELF_REPORT", "REPORTED", "PATIENT_REPORT"):
                matched_event_type = MedicationEventType.SELF_REPORT
            else:
                return (
                    None,
                    QuarantineReason.UNRECOGNIZED_EVENT_TYPE,
                    f"Unknown event type '{raw_event_type}'. Must be one of {[e.value for e in MedicationEventType]}",
                )

        raw_date = (row.get(mapping.effective_date_column) or "").strip()
        if not raw_date:
            return None, QuarantineReason.INVALID_TIMESTAMP, f"Missing date in '{mapping.effective_date_column}'"

        effective_time = self._parse_iso_or_custom_date(raw_date)
        if not effective_time:
            return (
                None,
                QuarantineReason.INVALID_TIMESTAMP,
                f"Cannot parse date '{raw_date}' in '{mapping.effective_date_column}'. Expected ISO 8601 or YYYY-MM-DD",
            )

        # Parse dose if present
        dose_val: Optional[float] = None
        raw_dose = (row.get(mapping.dose_column or "") or "").strip()
        if raw_dose:
            try:
                if raw_dose.startswith("-"):
                    return None, QuarantineReason.INVALID_DOSE_VALUE, f"Dose cannot be negative: '{raw_dose}'"
                # Remove non-numeric except dot
                cleaned_dose = re.sub(r"[^\d.]", "", raw_dose)
                if not cleaned_dose:
                    return None, QuarantineReason.INVALID_DOSE_VALUE, f"Invalid dose number: '{raw_dose}'"
                dose_val = float(cleaned_dose)
            except ValueError:
                return None, QuarantineReason.INVALID_DOSE_VALUE, f"Invalid dose number: '{raw_dose}'"

        brand_val = (row.get(mapping.brand_name_column or "") or "").strip() or None
        unit_val = (row.get(mapping.dose_unit_column or "") or "mg").strip()
        freq_val = (row.get(mapping.frequency_column or "") or "").strip() or None
        route_val = (row.get(mapping.route_column or "") or "ORAL").strip() or "ORAL"
        source_val = (row.get(mapping.source_system_column or "") or "CSV_IMPORT").strip() or "CSV_IMPORT"

        parsed = {
            "patient_id": patient_id,
            "medication_name": med_name,
            "brand_name": brand_val,
            "event_type": matched_event_type.value,
            "effective_time": effective_time,
            "dose": dose_val,
            "dose_unit": unit_val,
            "frequency": freq_val,
            "route": route_val,
            "source_system": source_val,
        }
        return parsed, None, None

    def _parse_iso_or_custom_date(self, date_str: str) -> Optional[datetime]:
        """Safely parse standard ISO 8601 or common clinic date formats into UTC datetime."""
        clean = date_str.strip().replace("Z", "+00:00")
        # Try isoformat
        try:
            dt = datetime.fromisoformat(clean)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            pass

        # Try common formats
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y"):
            try:
                dt = datetime.strptime(date_str.strip(), fmt)
                return dt.replace(tzinfo=timezone.utc)
            except ValueError:
                continue

        return None


# Global singleton instance
medication_ledger_service = MedicationLedgerService()
