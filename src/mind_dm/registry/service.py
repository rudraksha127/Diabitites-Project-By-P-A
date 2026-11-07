"""MIND-DM Patient Registry & Longitudinal Service.

Provides multi-tenant patient registration, deterministic duplicate detection,
anti-silent merge governance, wrong-patient unmerge correction, consultation
encounters, and longitudinal event timelines with 4-tier timestamps and source provenance.
"""

from __future__ import annotations

import difflib
import hashlib
import hmac
import re
import threading
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from mind_dm.api.errors import AppException, NotFoundException, ValidationException
from mind_dm.registry.models import (
    BiologicalSex,
    DuplicateCandidateResponse,
    DuplicateMatchType,
    DuplicateStatus,
    EncounterCreate,
    EncounterResponse,
    EncounterStatus,
    EncounterType,
    EventType,
    FreshnessStatus,
    MergeRequest,
    MergeResponse,
    PatientCreate,
    PatientResponse,
    PatientStatus,
    PatientTimelineResponse,
    ReassignEncounterRequest,
    ReassignEncounterResponse,
    TimelineEventResponse,
    UnmergeRequest,
    UnmergeResponse,
    VitalsDto,
)
from mind_dm.security.audit import audit_ledger
from mind_dm.security.models import UserRole, UserSecurityContext


class PatientRegistryService:
    """Thread-safe in-memory patient registry, encounter manager, and longitudinal store."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        # Storage structures: keyed by tenant_id -> {id: obj}
        self._patients: Dict[str, Dict[str, Dict[str, Any]]] = {}
        self._encounters: Dict[str, Dict[str, Dict[str, Any]]] = {}
        self._observations: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
        self._duplicate_candidates: Dict[str, Dict[str, Dict[str, Any]]] = {}
        self._tenant_salts: Dict[str, str] = {
            "org-apollo-delhi": "salt_apollo_delhi_2026_secure_key",
            "org-max-gurgaon": "salt_max_gurgaon_2026_secure_key",
            "tenant-apollo-mumbai": "salt_apollo_mumbai_2026_secure_key",
            "tenant-manipal-bengaluru": "salt_manipal_blr_2026_secure_key",
        }
        self._seed_initial_data()

    def _get_tenant_salt(self, tenant_id: str) -> str:
        return self._tenant_salts.get(tenant_id, f"default_salt_{tenant_id}")

    def compute_phone_hash(self, tenant_id: str, phone_e164: str) -> str:
        """Compute HMAC-SHA256 hash of phone number using tenant salt (BR-REG-001)."""
        clean_digits = re.sub(r"\D", "", phone_e164)[-10:]
        salt = self._get_tenant_salt(tenant_id).encode("utf-8")
        return hmac.new(salt, clean_digits.encode("utf-8"), hashlib.sha256).hexdigest()

    def mask_phone(self, phone_e164: str) -> str:
        """Mask middle digits of phone number for display."""
        digits = re.sub(r"\D", "", phone_e164)
        if len(digits) >= 10:
            return f"+91 {digits[-10:-7]}*** **{digits[-3:]}"
        return "+91 *** ***"

    def _calculate_name_similarity(self, name_a: str, name_b: str) -> float:
        """Calculate normalized string similarity ratio between names."""
        clean_a = re.sub(r"[^a-zA-Z\s]", "", name_a).lower().strip()
        clean_b = re.sub(r"[^a-zA-Z\s]", "", name_b).lower().strip()
        return difflib.SequenceMatcher(None, clean_a, clean_b).ratio()

    def register_patient(
        self,
        tenant_id: str,
        payload: PatientCreate,
        actor: UserSecurityContext,
        correlation_id: Optional[str] = None,
    ) -> Tuple[PatientResponse, List[DuplicateCandidateResponse]]:
        """Register a new patient and scan for duplicate candidates (BR-REG-003 / BR-REG-004).
        
        INVIOLABLE ACCEPTANCE GATE:
        No silent patient merge. When duplicate candidates are detected, candidate links
        are created for clinical/administrative review, but the new patient is registered distinctly.
        """
        with self._lock:
            tenant_patients = self._patients.setdefault(tenant_id, {})
            tenant_dupes = self._duplicate_candidates.setdefault(tenant_id, {})

            phone_hash = self.compute_phone_hash(tenant_id, payload.phone_e164)
            phone_masked = self.mask_phone(payload.phone_e164)
            current_time = datetime.now(timezone.utc).isoformat()

            new_patient_id = f"pat-{uuid.uuid4().hex[:8]}"
            uhid = payload.uhid or f"UHID-{tenant_id[:3].upper()}-{datetime.now().year}-{len(tenant_patients) + 1:04d}"

            patient_record = {
                "id": new_patient_id,
                "tenant_id": tenant_id,
                "full_name": payload.full_name,
                "year_of_birth": payload.year_of_birth,
                "biological_sex": payload.biological_sex.value,
                "phone_masked": phone_masked,
                "phone_hash": phone_hash,
                "uhid": uhid,
                "abha_id": payload.abha_id,
                "primary_diabetologist": payload.primary_diabetologist or "Unassigned Diabetologist",
                "status": PatientStatus.ACTIVE.value,
                "merged_into_id": None,
                "created_at": current_time,
                "updated_at": current_time,
            }

            # Scan existing active patients in this tenant for duplicate candidates
            detected_candidates: List[DuplicateCandidateResponse] = []
            for existing_id, existing in tenant_patients.items():
                if existing.get("status") != PatientStatus.ACTIVE.value:
                    continue

                # 1. Deterministic match: Phone hash + Year of Birth (BR-REG-003)
                if (
                    existing.get("phone_hash") == phone_hash
                    and existing.get("year_of_birth") == payload.year_of_birth
                ):
                    candidate_id = f"dup-{uuid.uuid4().hex[:8]}"
                    cand_dict = {
                        "candidate_id": candidate_id,
                        "tenant_id": tenant_id,
                        "patient_a_id": existing_id,
                        "patient_b_id": new_patient_id,
                        "match_type": DuplicateMatchType.DETERMINISTIC_PHONE_YOB.value,
                        "confidence_score": 0.98,
                        "status": DuplicateStatus.PENDING_REVIEW.value,
                        "detected_at": current_time,
                    }
                    tenant_dupes[candidate_id] = cand_dict
                    detected_candidates.append(
                        DuplicateCandidateResponse(
                            candidate_id=candidate_id,
                            tenant_id=tenant_id,
                            patient_a=PatientResponse(**existing),
                            patient_b=PatientResponse(**patient_record),
                            match_type=DuplicateMatchType.DETERMINISTIC_PHONE_YOB,
                            confidence_score=0.98,
                            status=DuplicateStatus.PENDING_REVIEW,
                            detected_at=current_time,
                        )
                    )
                    continue

                # 2. Probabilistic match: Name similarity >= 0.70 and Age delta <= 2 (BR-REG-004)
                name_sim = self._calculate_name_similarity(existing.get("full_name", ""), payload.full_name)
                age_delta = abs(existing.get("year_of_birth", 0) - payload.year_of_birth)
                if name_sim >= 0.70 and age_delta <= 2:
                    candidate_id = f"dup-{uuid.uuid4().hex[:8]}"
                    confidence = round(name_sim * (1.0 - (age_delta * 0.05)), 2)
                    cand_dict = {
                        "candidate_id": candidate_id,
                        "tenant_id": tenant_id,
                        "patient_a_id": existing_id,
                        "patient_b_id": new_patient_id,
                        "match_type": DuplicateMatchType.PROBABILISTIC_NAME_AGE.value,
                        "confidence_score": confidence,
                        "status": DuplicateStatus.PENDING_REVIEW.value,
                        "detected_at": current_time,
                    }
                    tenant_dupes[candidate_id] = cand_dict
                    detected_candidates.append(
                        DuplicateCandidateResponse(
                            candidate_id=candidate_id,
                            tenant_id=tenant_id,
                            patient_a=PatientResponse(**existing),
                            patient_b=PatientResponse(**patient_record),
                            match_type=DuplicateMatchType.PROBABILISTIC_NAME_AGE,
                            confidence_score=confidence,
                            status=DuplicateStatus.PENDING_REVIEW,
                            detected_at=current_time,
                        )
                    )

            # Store the new patient record
            tenant_patients[new_patient_id] = patient_record

            # Audit record
            audit_ledger.record_event(
                tenant_id=tenant_id,
                user_id=actor.user_id,
                action="PATIENT_REGISTERED",
                resource_type="Patient",
                resource_id=new_patient_id,
                details={
                    "uhid": uhid,
                    "duplicate_candidates_count": len(detected_candidates),
                },
                correlation_id=correlation_id,
            )

            return PatientResponse(**patient_record), detected_candidates

    def list_patients(
        self,
        tenant_id: str,
        query: Optional[str] = None,
        status: Optional[PatientStatus] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[PatientResponse]:
        """List and search patients for a given tenant."""
        with self._lock:
            tenant_patients = self._patients.get(tenant_id, {})
            results: List[PatientResponse] = []

            for p in tenant_patients.values():
                if status and p.get("status") != status.value:
                    continue
                if query:
                    q = query.lower().strip()
                    name_match = q in p.get("full_name", "").lower()
                    uhid_match = q in p.get("uhid", "").lower()
                    abha_match = q in (p.get("abha_id") or "").lower()
                    diab_match = q in p.get("primary_diabetologist", "").lower()
                    if not (name_match or uhid_match or abha_match or diab_match):
                        continue
                results.append(PatientResponse(**p))

            # Newest first
            results.sort(key=lambda x: x.created_at, reverse=True)
            return results[offset : offset + limit]

    def get_patient(self, tenant_id: str, patient_id: str) -> PatientResponse:
        """Retrieve patient record by ID, resolving merged pointers."""
        with self._lock:
            tenant_patients = self._patients.get(tenant_id, {})
            patient = tenant_patients.get(patient_id)
            if not patient:
                raise NotFoundException(detail=f"Patient {patient_id} not found in organization.")
            return PatientResponse(**patient)

    def list_duplicate_candidates(
        self,
        tenant_id: str,
        status: Optional[DuplicateStatus] = None,
    ) -> List[DuplicateCandidateResponse]:
        """List detected duplicate candidate pairs for human review."""
        with self._lock:
            tenant_dupes = self._duplicate_candidates.get(tenant_id, {})
            tenant_patients = self._patients.get(tenant_id, {})
            candidates: List[DuplicateCandidateResponse] = []

            for c in tenant_dupes.values():
                if status and c.get("status") != status.value:
                    continue
                p_a = tenant_patients.get(c["patient_a_id"])
                p_b = tenant_patients.get(c["patient_b_id"])
                if p_a and p_b:
                    candidates.append(
                        DuplicateCandidateResponse(
                            candidate_id=c["candidate_id"],
                            tenant_id=tenant_id,
                            patient_a=PatientResponse(**p_a),
                            patient_b=PatientResponse(**p_b),
                            match_type=DuplicateMatchType(c["match_type"]),
                            confidence_score=c["confidence_score"],
                            status=DuplicateStatus(c["status"]),
                            detected_at=c["detected_at"],
                        )
                    )
            return candidates

    def merge_patients(
        self,
        tenant_id: str,
        req: MergeRequest,
        actor: UserSecurityContext,
        correlation_id: Optional[str] = None,
    ) -> MergeResponse:
        """Execute a human-confirmed patient merge (BR-REG-005).
        
        INVIOLABLE ACCEPTANCE GATE:
        No silent patient merge. Merges must be explicitly executed by a verified RMP
        or Clinic Admin with a documented clinical reason. Source patient is marked MERGED
        and linked to the target patient, retaining full audit traceability.
        """
        with self._lock:
            tenant_patients = self._patients.get(tenant_id, {})
            source = tenant_patients.get(req.source_patient_id)
            target = tenant_patients.get(req.target_patient_id)

            if not source or not target:
                raise NotFoundException(detail="One or both patient records not found in organization.")

            if req.source_patient_id == req.target_patient_id:
                raise ValidationException(detail="Cannot merge a patient into themselves.")

            if source.get("status") == PatientStatus.MERGED.value:
                raise AppException(
                    status_code=400,
                    error_code="ERR-MRG-ALREADY-MERGED",
                    title="Source Patient Already Merged",
                    detail=f"Patient {req.source_patient_id} is already merged into {source.get('merged_into_id')}.",
                )

            merge_time = datetime.now(timezone.utc).isoformat()
            merge_id = f"mrg-{uuid.uuid4().hex[:8]}"

            # Update source patient to MERGED status
            source["status"] = PatientStatus.MERGED.value
            source["merged_into_id"] = req.target_patient_id
            source["updated_at"] = merge_time

            # Re-associate encounters and observations from source to target
            tenant_encounters = self._encounters.get(tenant_id, {})
            reassigned_encounters = 0
            for enc in tenant_encounters.values():
                if enc.get("patient_id") == req.source_patient_id:
                    enc["patient_id"] = req.target_patient_id
                    enc["original_patient_id"] = req.source_patient_id
                    reassigned_encounters += 1

            tenant_obs = self._observations.get(tenant_id, {})
            source_obs = tenant_obs.get(req.source_patient_id, [])
            target_obs = tenant_obs.setdefault(req.target_patient_id, [])
            for obs in source_obs:
                obs["original_patient_id"] = req.source_patient_id
                target_obs.append(obs)
            tenant_obs[req.source_patient_id] = []

            # Mark duplicate candidate as resolved if applicable
            tenant_dupes = self._duplicate_candidates.get(tenant_id, {})
            for d in tenant_dupes.values():
                if (
                    (d["patient_a_id"] == req.source_patient_id and d["patient_b_id"] == req.target_patient_id)
                    or (d["patient_a_id"] == req.target_patient_id and d["patient_b_id"] == req.source_patient_id)
                ):
                    d["status"] = DuplicateStatus.MERGED.value
                    d["resolved_at"] = merge_time
                    d["resolved_by"] = actor.user_id

            # Emit tamper-evident audit ledger event
            audit_entry = audit_ledger.record_event(
                tenant_id=tenant_id,
                user_id=actor.user_id,
                action="PATIENTS_MERGED",
                resource_type="PatientMerge",
                resource_id=merge_id,
                details={
                    "source_patient_id": req.source_patient_id,
                    "target_patient_id": req.target_patient_id,
                    "reason": req.reason,
                    "reassigned_encounters_count": reassigned_encounters,
                },
                correlation_id=correlation_id,
            )

            return MergeResponse(
                merge_id=merge_id,
                tenant_id=tenant_id,
                source_patient_id=req.source_patient_id,
                target_patient_id=req.target_patient_id,
                merged_by=actor.user_id,
                merged_at=merge_time,
                audit_id=audit_entry.entry_id,
            )

    def unmerge_patient(
        self,
        tenant_id: str,
        req: UnmergeRequest,
        actor: UserSecurityContext,
        correlation_id: Optional[str] = None,
    ) -> UnmergeResponse:
        """Safely restore a merged patient record (Wrong-Patient Correction).
        
        INVIOLABLE ACCEPTANCE GATE:
        Wrong-patient correction is auditable. Restores the mistakenly merged patient
        to ACTIVE status and writes an immutable audit record.
        """
        with self._lock:
            tenant_patients = self._patients.get(tenant_id, {})
            patient = tenant_patients.get(req.merged_patient_id)

            if not patient:
                raise NotFoundException(detail=f"Patient {req.merged_patient_id} not found in organization.")

            if patient.get("status") != PatientStatus.MERGED.value:
                raise AppException(
                    status_code=400,
                    error_code="ERR-MRG-NOT-MERGED",
                    title="Patient Not Merged",
                    detail=f"Patient {req.merged_patient_id} is in status {patient.get('status')} and cannot be unmerged.",
                )

            target_id = patient.get("merged_into_id")
            unmerge_time = datetime.now(timezone.utc).isoformat()
            unmerge_id = f"unmrg-{uuid.uuid4().hex[:8]}"

            # Restore patient
            patient["status"] = PatientStatus.ACTIVE.value
            patient["merged_into_id"] = None
            patient["updated_at"] = unmerge_time

            # Restore encounters that originally belonged to this patient
            tenant_encounters = self._encounters.get(tenant_id, {})
            restored_encounters = 0
            for enc in tenant_encounters.values():
                if enc.get("original_patient_id") == req.merged_patient_id:
                    enc["patient_id"] = req.merged_patient_id
                    enc.pop("original_patient_id", None)
                    restored_encounters += 1

            # Restore observations that originally belonged to this patient
            tenant_obs = self._observations.get(tenant_id, {})
            target_obs = tenant_obs.get(target_id, [])
            kept_target_obs: List[Dict[str, Any]] = []
            restored_source_obs: List[Dict[str, Any]] = []

            for obs in target_obs:
                if obs.get("original_patient_id") == req.merged_patient_id:
                    obs.pop("original_patient_id", None)
                    restored_source_obs.append(obs)
                else:
                    kept_target_obs.append(obs)

            tenant_obs[target_id] = kept_target_obs
            tenant_obs[req.merged_patient_id] = restored_source_obs

            # Write tamper-evident audit ledger event
            audit_entry = audit_ledger.record_event(
                tenant_id=tenant_id,
                user_id=actor.user_id,
                action="PATIENT_UNMERGED",
                resource_type="PatientCorrection",
                resource_id=unmerge_id,
                details={
                    "restored_patient_id": req.merged_patient_id,
                    "previous_target_patient_id": target_id,
                    "reason": req.reason,
                    "restored_encounters_count": restored_encounters,
                },
                correlation_id=correlation_id,
            )

            return UnmergeResponse(
                unmerge_id=unmerge_id,
                tenant_id=tenant_id,
                restored_patient_id=req.merged_patient_id,
                unmerged_by=actor.user_id,
                unmerged_at=unmerge_time,
                audit_id=audit_entry.entry_id,
            )

    def reassign_encounter(
        self,
        tenant_id: str,
        encounter_id: str,
        req: ReassignEncounterRequest,
        actor: UserSecurityContext,
        correlation_id: Optional[str] = None,
    ) -> ReassignEncounterResponse:
        """Transfer an encounter from one patient to another (Wrong-Patient Record Correction)."""
        with self._lock:
            tenant_encounters = self._encounters.get(tenant_id, {})
            encounter = tenant_encounters.get(encounter_id)
            if not encounter:
                raise NotFoundException(detail=f"Encounter {encounter_id} not found in organization.")

            tenant_patients = self._patients.get(tenant_id, {})
            target_patient = tenant_patients.get(req.target_patient_id)
            if not target_patient:
                raise NotFoundException(detail=f"Target patient {req.target_patient_id} not found.")

            from_patient_id = encounter.get("patient_id")
            if from_patient_id == req.target_patient_id:
                raise ValidationException(detail="Encounter is already assigned to this target patient.")

            reassign_time = datetime.now(timezone.utc).isoformat()
            encounter["patient_id"] = req.target_patient_id

            # Audit record
            audit_entry = audit_ledger.record_event(
                tenant_id=tenant_id,
                user_id=actor.user_id,
                action="ENCOUNTER_REASSIGNED",
                resource_type="EncounterCorrection",
                resource_id=encounter_id,
                details={
                    "encounter_id": encounter_id,
                    "from_patient_id": from_patient_id,
                    "to_patient_id": req.target_patient_id,
                    "reason": req.reason,
                },
                correlation_id=correlation_id,
            )

            return ReassignEncounterResponse(
                encounter_id=encounter_id,
                from_patient_id=from_patient_id,
                to_patient_id=req.target_patient_id,
                reassigned_by=actor.user_id,
                reassigned_at=reassign_time,
                audit_id=audit_entry.entry_id,
            )

    def create_encounter(
        self,
        tenant_id: str,
        patient_id: str,
        payload: EncounterCreate,
        actor: UserSecurityContext,
        correlation_id: Optional[str] = None,
    ) -> EncounterResponse:
        """Document a consultation encounter for a patient."""
        with self._lock:
            tenant_patients = self._patients.get(tenant_id, {})
            if patient_id not in tenant_patients:
                raise NotFoundException(detail=f"Patient {patient_id} not found in organization.")

            tenant_encounters = self._encounters.setdefault(tenant_id, {})
            enc_id = f"enc-{uuid.uuid4().hex[:8]}"

            enc_record = {
                "id": enc_id,
                "tenant_id": tenant_id,
                "patient_id": patient_id,
                "clinician_id": actor.user_id,
                "clinician_name": actor.roles[0].value if actor.roles else "Clinician",
                "encounter_type": payload.encounter_type.value,
                "encounter_date": payload.encounter_date,
                "status": EncounterStatus.IN_PROGRESS.value,
                "clinical_impression": payload.clinical_impression,
                "clinical_notes": payload.clinical_notes,
                "vitals": payload.vitals.model_dump() if payload.vitals else None,
                "is_signed": False,
                "signed_by": None,
                "signed_at": None,
            }

            tenant_encounters[enc_id] = enc_record

            # If vitals were recorded, create observation rows on the timeline
            if payload.vitals:
                tenant_obs = self._observations.setdefault(tenant_id, {}).setdefault(patient_id, [])
                now_str = datetime.now(timezone.utc).isoformat()
                if payload.vitals.systolic_bp:
                    tenant_obs.append({
                        "event_id": f"obs-{uuid.uuid4().hex[:8]}",
                        "patient_id": patient_id,
                        "event_type": EventType.VITAL_SIGN.value,
                        "observation_code": "8480-6",
                        "observation_name": "Systolic Blood Pressure",
                        "raw_value": str(payload.vitals.systolic_bp),
                        "raw_unit": "mmHg",
                        "canonical_value": float(payload.vitals.systolic_bp),
                        "canonical_unit": "mmHg",
                        "source_system": "Outpatient-HIS",
                        "source_lab_name": "Clinic Vitals Triage Station",
                        "source_artifact_sha256": hashlib.sha256(f"{enc_id}_sbp".encode()).hexdigest(),
                        "effective_time": f"{payload.encounter_date}T09:30:00Z",
                        "recorded_time": f"{payload.encounter_date}T09:35:00Z",
                        "received_time": now_str,
                        "available_time": now_str,
                    })

            audit_ledger.record_event(
                tenant_id=tenant_id,
                user_id=actor.user_id,
                action="ENCOUNTER_CREATED",
                resource_type="Encounter",
                resource_id=enc_id,
                details={"patient_id": patient_id, "encounter_type": payload.encounter_type.value},
                correlation_id=correlation_id,
            )

            return EncounterResponse(**enc_record)

    def list_encounters(self, tenant_id: str, patient_id: str) -> List[EncounterResponse]:
        """List all consultation encounters for a patient."""
        with self._lock:
            tenant_encounters = self._encounters.get(tenant_id, {})
            results = [
                EncounterResponse(**enc)
                for enc in tenant_encounters.values()
                if enc.get("patient_id") == patient_id
            ]
            results.sort(key=lambda x: x.encounter_date, reverse=True)
            return results

    def get_patient_timeline(
        self,
        tenant_id: str,
        patient_id: str,
        actor: UserSecurityContext,
        correlation_id: Optional[str] = None,
    ) -> PatientTimelineResponse:
        """Retrieve longitudinal event timeline with 4-tier timestamps, source provenance, and freshness.
        
        INVIOLABLE ACCEPTANCE GATE:
        Every timeline row strictly shows certified source lab provenance, 4-tier decoupled
        timestamps (effective, recorded, received, available), original raw vs canonical values,
        and freshness context.
        """
        with self._lock:
            tenant_patients = self._patients.get(tenant_id, {})
            patient = tenant_patients.get(patient_id)
            if not patient:
                raise NotFoundException(detail=f"Patient {patient_id} not found in organization.")

            tenant_obs = self._observations.get(tenant_id, {}).get(patient_id, [])
            now = datetime.now(timezone.utc)

            event_responses: List[TimelineEventResponse] = []
            for obs in tenant_obs:
                eff_time_str = obs.get("effective_time")
                try:
                    eff_dt = datetime.fromisoformat(eff_time_str.replace("Z", "+00:00"))
                    days_ago = max(0, (now - eff_dt).days)
                except Exception:
                    days_ago = 30

                if days_ago < 90:
                    freshness = FreshnessStatus.CURRENT
                elif days_ago <= 180:
                    freshness = FreshnessStatus.MODERATE
                else:
                    freshness = FreshnessStatus.STALE

                # Biological boundary audit
                is_oob = False
                val = obs.get("canonical_value", 0.0)
                code = obs.get("observation_code", "")
                if code == "4548-4":  # HbA1c
                    is_oob = val < 4.0 or val > 14.0
                elif code in ("2339-0", "15074-8"):  # Glucose
                    is_oob = val < 70.0 or val > 250.0
                elif code == "8480-6":  # SBP
                    is_oob = val < 90.0 or val > 180.0

                event_responses.append(
                    TimelineEventResponse(
                        event_id=obs["event_id"],
                        patient_id=patient_id,
                        event_type=EventType(obs["event_type"]),
                        observation_code=obs["observation_code"],
                        observation_name=obs["observation_name"],
                        raw_value=obs["raw_value"],
                        raw_unit=obs["raw_unit"],
                        canonical_value=obs["canonical_value"],
                        canonical_unit=obs["canonical_unit"],
                        source_system=obs["source_system"],
                        source_lab_name=obs["source_lab_name"],
                        source_artifact_sha256=obs["source_artifact_sha256"],
                        effective_time=obs["effective_time"],
                        recorded_time=obs["recorded_time"],
                        received_time=obs["received_time"],
                        available_time=obs["available_time"],
                        days_since_observation=days_ago,
                        freshness_status=freshness,
                        is_out_of_bounds=is_oob,
                    )
                )

            # Order reverse chronological (newest first)
            event_responses.sort(key=lambda x: x.effective_time, reverse=True)

            audit_ledger.record_event(
                tenant_id=tenant_id,
                user_id=actor.user_id,
                action="TIMELINE_VIEWED",
                resource_type="PatientTimeline",
                resource_id=patient_id,
                details={"event_count": len(event_responses)},
                correlation_id=correlation_id,
            )

            return PatientTimelineResponse(
                patient_id=patient_id,
                uhid=patient["uhid"],
                full_name=patient["full_name"],
                total_events=len(event_responses),
                events=event_responses,
            )

    def _seed_initial_data(self) -> None:
        """Seed realistic clinical patients, encounters, and longitudinal records for testing."""
        apollo_tenant = "org-apollo-delhi"
        max_tenant = "org-max-gurgaon"

        # Patient 1: Vikram Malhotra (Apollo Delhi)
        p1_id = "pat-del-001"
        self._patients.setdefault(apollo_tenant, {})[p1_id] = {
            "id": p1_id,
            "tenant_id": apollo_tenant,
            "full_name": "Vikram Malhotra",
            "year_of_birth": 1968,
            "biological_sex": "M",
            "phone_masked": "+91 98111*** **123",
            "phone_hash": self.compute_phone_hash(apollo_tenant, "+919811122123"),
            "uhid": "DEL-2024-8101",
            "abha_id": "vikram.malhotra@abdm",
            "primary_diabetologist": "Dr. Rajesh Sharma, MD (Diabetology)",
            "status": PatientStatus.ACTIVE.value,
            "merged_into_id": None,
            "created_at": "2024-01-10T10:00:00Z",
            "updated_at": "2026-10-15T14:30:00Z",
        }

        # Multi-year longitudinal observations for Vikram Malhotra
        obs_list = self._observations.setdefault(apollo_tenant, {}).setdefault(p1_id, [])
        sample_observations = [
            {
                "event_id": "obs-del-001",
                "patient_id": p1_id,
                "event_type": EventType.LAB_OBSERVATION.value,
                "observation_code": "4548-4",
                "observation_name": "Hemoglobin A1c (HbA1c)",
                "raw_value": "8.8",
                "raw_unit": "%",
                "canonical_value": 8.8,
                "canonical_unit": "%",
                "source_system": "LIMS-DrLalPath",
                "source_lab_name": "Dr. Lal PathLabs National Reference Lab, Rohini",
                "source_artifact_sha256": "4b6c38210f9e917d05779c1e1bc2a94567ef091a1420b923101c59bb7e934a12",
                "effective_time": "2026-10-10T08:15:00Z",
                "recorded_time": "2026-10-10T14:20:00Z",
                "received_time": "2026-10-10T16:05:00Z",
                "available_time": "2026-10-10T16:10:00Z",
            },
            {
                "event_id": "obs-del-002",
                "patient_id": p1_id,
                "event_type": EventType.LAB_OBSERVATION.value,
                "observation_code": "2339-0",
                "observation_name": "Fasting Plasma Glucose",
                "raw_value": "178.0",
                "raw_unit": "mg/dL",
                "canonical_value": 178.0,
                "canonical_unit": "mg/dL",
                "source_system": "LIMS-DrLalPath",
                "source_lab_name": "Dr. Lal PathLabs National Reference Lab, Rohini",
                "source_artifact_sha256": "4b6c38210f9e917d05779c1e1bc2a94567ef091a1420b923101c59bb7e934a12",
                "effective_time": "2026-10-10T08:15:00Z",
                "recorded_time": "2026-10-10T14:20:00Z",
                "received_time": "2026-10-10T16:05:00Z",
                "available_time": "2026-10-10T16:10:00Z",
            },
            {
                "event_id": "obs-del-003",
                "patient_id": p1_id,
                "event_type": EventType.LAB_OBSERVATION.value,
                "observation_code": "4548-4",
                "observation_name": "Hemoglobin A1c (HbA1c)",
                "raw_value": "8.1",
                "raw_unit": "%",
                "canonical_value": 8.1,
                "canonical_unit": "%",
                "source_system": "Apollo-LIS",
                "source_lab_name": "Apollo Hospitals Central Pathology Lab, New Delhi",
                "source_artifact_sha256": "9a1f4e223c8a77d12480b15c4d69ea81b0f591283c7a0914dbef18917823c102",
                "effective_time": "2026-04-12T09:00:00Z",
                "recorded_time": "2026-04-12T13:45:00Z",
                "received_time": "2026-04-12T15:00:00Z",
                "available_time": "2026-04-12T15:05:00Z",
            },
            {
                "event_id": "obs-del-004",
                "patient_id": p1_id,
                "event_type": EventType.LAB_OBSERVATION.value,
                "observation_code": "4548-4",
                "observation_name": "Hemoglobin A1c (HbA1c)",
                "raw_value": "7.4",
                "raw_unit": "%",
                "canonical_value": 7.4,
                "canonical_unit": "%",
                "source_system": "Apollo-LIS",
                "source_lab_name": "Apollo Hospitals Central Pathology Lab, New Delhi",
                "source_artifact_sha256": "127ef9a81230491823048a091823094812309812409812309812039812093812",
                "effective_time": "2025-10-05T08:30:00Z",
                "recorded_time": "2025-10-05T12:00:00Z",
                "received_time": "2025-10-05T13:10:00Z",
                "available_time": "2025-10-05T13:15:00Z",
            },
            {
                "event_id": "obs-del-005",
                "patient_id": p1_id,
                "event_type": EventType.VITAL_SIGN.value,
                "observation_code": "8480-6",
                "observation_name": "Systolic Blood Pressure",
                "raw_value": "142",
                "raw_unit": "mmHg",
                "canonical_value": 142.0,
                "canonical_unit": "mmHg",
                "source_system": "Outpatient-HIS",
                "source_lab_name": "Apollo OPD Vitals Room 4",
                "source_artifact_sha256": "7812938102938102938102938102938102938102938102938102938102938102",
                "effective_time": "2026-10-12T10:15:00Z",
                "recorded_time": "2026-10-12T10:20:00Z",
                "received_time": "2026-10-12T10:22:00Z",
                "available_time": "2026-10-12T10:25:00Z",
            },
        ]
        obs_list.extend(sample_observations)

        # Seed Encounters for Vikram Malhotra
        enc_dict = self._encounters.setdefault(apollo_tenant, {})
        enc_dict["enc-del-001"] = {
            "id": "enc-del-001",
            "tenant_id": apollo_tenant,
            "patient_id": p1_id,
            "clinician_id": "usr-rmp-001",
            "clinician_name": "Dr. Rajesh Sharma, MD",
            "encounter_type": EncounterType.AMBULATORY.value,
            "encounter_date": "2026-10-12",
            "status": EncounterStatus.FINALIZED.value,
            "clinical_impression": "Type 2 Diabetes, worsening glycemic control (HbA1c 8.8%). Escalating oral therapy.",
            "clinical_notes": "Patient reports missed evening doses of Metformin due to gastrointestinal intolerance. Added SGLT2i Empagliflozin 10mg OD.",
            "vitals": {"systolic_bp": 142, "diastolic_bp": 88, "pulse": 78, "bmi": 28.4, "weight_kg": 82.5},
            "is_signed": True,
            "signed_by": "usr-rmp-001",
            "signed_at": "2026-10-12T11:00:00Z",
        }

        # Patient 2: Sunita Kapoor (Max Gurgaon)
        p2_id = "pat-ggn-001"
        self._patients.setdefault(max_tenant, {})[p2_id] = {
            "id": p2_id,
            "tenant_id": max_tenant,
            "full_name": "Sunita Kapoor",
            "year_of_birth": 1974,
            "biological_sex": "F",
            "phone_masked": "+91 98222*** **456",
            "phone_hash": self.compute_phone_hash(max_tenant, "+919822233456"),
            "uhid": "GGN-2024-5102",
            "abha_id": "sunita.kapoor@abdm",
            "primary_diabetologist": "Dr. Priya Sengupta, MD",
            "status": PatientStatus.ACTIVE.value,
            "merged_into_id": None,
            "created_at": "2024-03-15T11:00:00Z",
            "updated_at": "2026-09-20T16:00:00Z",
        }

        # Seed Duplicate Candidate pair in Apollo Delhi for testing
        p3_id = "pat-del-002"
        self._patients.setdefault(apollo_tenant, {})[p3_id] = {
            "id": p3_id,
            "tenant_id": apollo_tenant,
            "full_name": "Vikram K. Malhotra",
            "year_of_birth": 1968,
            "biological_sex": "M",
            "phone_masked": "+91 98111*** **123",
            "phone_hash": self.compute_phone_hash(apollo_tenant, "+919811122123"),
            "uhid": "DEL-2024-9901",
            "abha_id": None,
            "primary_diabetologist": "Dr. Rajesh Sharma, MD",
            "status": PatientStatus.ACTIVE.value,
            "merged_into_id": None,
            "created_at": "2026-09-01T12:00:00Z",
            "updated_at": "2026-09-01T12:00:00Z",
        }

        # Register seeded candidate link
        self._duplicate_candidates.setdefault(apollo_tenant, {})["dup-seed-001"] = {
            "candidate_id": "dup-seed-001",
            "tenant_id": apollo_tenant,
            "patient_a_id": p1_id,
            "patient_b_id": p3_id,
            "match_type": DuplicateMatchType.DETERMINISTIC_PHONE_YOB.value,
            "confidence_score": 0.98,
            "status": DuplicateStatus.PENDING_REVIEW.value,
            "detected_at": "2026-09-01T12:00:00Z",
        }

        # Seed legacy demo tenants & patients for test compatibility
        mum_tenant = "tenant-apollo-mumbai"
        blr_tenant = "tenant-manipal-bengaluru"

        self._patients.setdefault(mum_tenant, {})["pat-mum-001"] = {
            "id": "pat-mum-001",
            "tenant_id": mum_tenant,
            "full_name": "Ramesh V. Patel",
            "name": "Ramesh V. Patel",
            "year_of_birth": 1968,
            "age": 58,
            "biological_sex": "M",
            "gender": "M",
            "phone_masked": "+91 98200*** **921",
            "phone_hash": self.compute_phone_hash(mum_tenant, "+919820011921"),
            "uhid": "MUM-2024-8921",
            "abha_id": "ramesh.patel@abdm",
            "primary_diabetologist": "Dr. Rajesh Sharma, MD",
            "status": PatientStatus.ACTIVE.value,
            "merged_into_id": None,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        }

        self._patients.setdefault(blr_tenant, {})["pat-blr-001"] = {
            "id": "pat-blr-001",
            "tenant_id": blr_tenant,
            "full_name": "Kavita R. Rao",
            "name": "Kavita R. Rao",
            "year_of_birth": 1974,
            "age": 52,
            "biological_sex": "F",
            "gender": "F",
            "phone_masked": "+91 98450*** **102",
            "phone_hash": self.compute_phone_hash(blr_tenant, "+919845011102"),
            "uhid": "BLR-2024-4102",
            "abha_id": "kavita.rao@abdm",
            "primary_diabetologist": "Dr. Sunita Rao, DNB",
            "status": PatientStatus.ACTIVE.value,
            "merged_into_id": None,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        }

        enc_mum = self._encounters.setdefault(mum_tenant, {})
        enc_mum["enc-mum-001"] = {
            "id": "enc-mum-001",
            "tenant_id": mum_tenant,
            "patient_id": "pat-mum-001",
            "clinician_id": "usr-rmp-001",
            "clinician_name": "Dr. Rajesh Sharma, MD",
            "encounter_type": EncounterType.AMBULATORY.value,
            "encounter_date": "2024-10-14",
            "status": EncounterStatus.IN_PROGRESS.value,
            "clinical_impression": "Type 2 Diabetes, uncontrolled (HbA1c 8.4%). Adherence to Metformin verified.",
            "clinical_notes": "Follow-up consultation.",
            "is_signed": False,
            "signed_by": None,
            "signed_at": None,
        }
        enc_mum["enc-mum-signed"] = {
            "id": "enc-mum-signed",
            "tenant_id": mum_tenant,
            "patient_id": "pat-mum-001",
            "clinician_id": "usr-rmp-001",
            "clinician_name": "Dr. Rajesh Sharma, MD",
            "encounter_type": EncounterType.AMBULATORY.value,
            "encounter_date": "2024-06-10",
            "status": EncounterStatus.FINALIZED.value,
            "clinical_impression": "Stable outpatient follow-up. Add SGLT2i inhibitor.",
            "clinical_notes": "Signed and finalized note.",
            "is_signed": True,
            "signed_by": "usr-rmp-001",
            "signed_at": "2024-06-10T11:00:00Z",
        }


# Singleton service instance
patient_registry_service = PatientRegistryService()
