"""MIND-DM Typed API Client (Python SDK).

Provides resilient HTTP communications with automatic correlation ID injection,
retry capabilities, and RFC 7807 problem details error mapping.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional
import httpx

from mind_dm.api.errors import AppException, NotFoundException, UnauthorizedException, ForbiddenException, ValidationException
from mind_dm.api.routes.system import HealthStatus, RouteEntry, SystemInfo


class MindDmClient:
    """Synchronous resilient HTTP client for MIND-DM platform services."""

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        auth_token: Optional[str] = None,
        timeout: float = 10.0,
        transport: Optional[httpx.BaseTransport] = None,
        client: Optional[Any] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token
        self.timeout = timeout
        if client is not None:
            self._client = client
        else:
            self._client = httpx.Client(
                base_url=self.base_url,
                timeout=self.timeout,
                transport=transport,
            )

    def _build_headers(self, request_id: Optional[str] = None) -> Dict[str, str]:
        headers = {
            "Accept": "application/json, application/problem+json",
            "X-Request-ID": request_id or f"client-{uuid.uuid4().hex[:12]}",
        }
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        return headers

    def _handle_response(self, response: httpx.Response) -> Any:
        if response.is_success:
            if response.status_code == 204:
                return None
            return response.json()

        # Parse RFC 7807 Problem Details
        try:
            problem = response.json()
            error_code = problem.get("error_code", f"ERR-HTTP-{response.status_code}")
            detail = problem.get("detail", response.text)
            title = problem.get("title", "Error")
            type_uri = problem.get("type")
            invalid_params = problem.get("invalid_params")
        except Exception:
            error_code = f"ERR-HTTP-{response.status_code}"
            detail = response.text
            title = "HTTP Error"
            type_uri = None
            invalid_params = None

        if response.status_code == 404:
            raise NotFoundException(detail=detail, error_code=error_code)
        elif response.status_code == 401:
            raise UnauthorizedException(detail=detail)
        elif response.status_code == 403:
            raise ForbiddenException(detail=detail)
        elif response.status_code == 422:
            raise ValidationException(detail=detail, error_code=error_code, invalid_params=invalid_params)
        else:
            raise AppException(
                status_code=response.status_code,
                error_code=error_code,
                title=title,
                detail=detail,
                type_uri=type_uri,
                invalid_params=invalid_params,
            )

    def get_health(self) -> HealthStatus:
        """Query application health status."""
        resp = self._client.get("/health", headers=self._build_headers())
        data = self._handle_response(resp)
        return HealthStatus(**data)

    def get_system_info(self) -> SystemInfo:
        """Query system metadata and statutory non-device CDS classification."""
        resp = self._client.get("/api/v1/system/info", headers=self._build_headers())
        data = self._handle_response(resp)
        return SystemInfo(**data)

    def get_route_inventory(self) -> List[RouteEntry]:
        """Query authoritative 20-endpoint route matrix."""
        resp = self._client.get("/api/v1/system/routes", headers=self._build_headers())
        data = self._handle_response(resp)
        return [RouteEntry(**entry) for entry in data]

    def login(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate user with credentials."""
        resp = self._client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def verify_mfa(self, session_token: str, mfa_code: str) -> Dict[str, Any]:
        """Complete second-factor TOTP challenge."""
        resp = self._client.post(
            "/api/v1/auth/mfa/challenge",
            json={"session_token": session_token, "mfa_code": mfa_code},
            headers=self._build_headers(),
        )
        data = self._handle_response(resp)
        if "access_token" in data:
            self.auth_token = data["access_token"]
        return data

    def logout(self) -> Dict[str, Any]:
        """Revoke active session token."""
        resp = self._client.post("/api/v1/auth/logout", headers=self._build_headers())
        data = self._handle_response(resp)
        self.auth_token = None
        return data

    def get_me(self) -> Dict[str, Any]:
        """Retrieve active user security context."""
        resp = self._client.get("/api/v1/auth/me", headers=self._build_headers())
        return self._handle_response(resp)

    def invoke_break_glass(
        self,
        incident_ticket_id: str,
        reason: str,
        approver_email: str,
    ) -> Dict[str, Any]:
        """Invoke dual-custody emergency break-glass protocol."""
        resp = self._client.post(
            "/api/v1/auth/break-glass",
            json={
                "incident_ticket_id": incident_ticket_id,
                "reason": reason,
                "approver_email": approver_email,
            },
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    # ---------------------------------------------------------------------------
    # Patient Registry & Longitudinal Records
    # ---------------------------------------------------------------------------

    def list_patients(
        self,
        q: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """Query patient directory within tenant."""
        params: Dict[str, Any] = {"limit": limit, "offset": offset}
        if q:
            params["q"] = q
        if status:
            params["status"] = status
        resp = self._client.get("/api/v1/patients", params=params, headers=self._build_headers())
        return self._handle_response(resp)

    def register_patient(
        self,
        full_name: str,
        year_of_birth: int,
        biological_sex: str,
        phone_e164: str,
        uhid: Optional[str] = None,
        abha_id: Optional[str] = None,
        primary_diabetologist: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Register a new patient and evaluate duplicate criteria."""
        payload = {
            "full_name": full_name,
            "year_of_birth": year_of_birth,
            "biological_sex": biological_sex,
            "phone_e164": phone_e164,
            "uhid": uhid,
            "abha_id": abha_id,
            "primary_diabetologist": primary_diabetologist,
        }
        resp = self._client.post("/api/v1/patients", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def get_patient(self, patient_id: str) -> Dict[str, Any]:
        """Retrieve patient profile with tenant isolation assertion."""
        resp = self._client.get(f"/api/v1/patients/{patient_id}", headers=self._build_headers())
        return self._handle_response(resp)

    def get_patient_timeline(self, patient_id: str) -> Dict[str, Any]:
        """Query longitudinal patient timeline with 4-tier timestamps and provenance."""
        resp = self._client.get(f"/api/v1/patients/{patient_id}/timeline", headers=self._build_headers())
        return self._handle_response(resp)

    def list_duplicate_candidates(self) -> List[Dict[str, Any]]:
        """List pending duplicate candidates for human review."""
        resp = self._client.get("/api/v1/patients/duplicates/pending", headers=self._build_headers())
        return self._handle_response(resp)

    def merge_patients(
        self,
        source_patient_id: str,
        target_patient_id: str,
        reason: str,
    ) -> Dict[str, Any]:
        """Execute a human-confirmed patient merge."""
        payload = {
            "source_patient_id": source_patient_id,
            "target_patient_id": target_patient_id,
            "reason": reason,
        }
        resp = self._client.post("/api/v1/patients/merge", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def unmerge_patient(self, merged_patient_id: str, reason: str) -> Dict[str, Any]:
        """Safely restore a merged patient (Wrong-Patient Record Correction)."""
        payload = {
            "merged_patient_id": merged_patient_id,
            "reason": reason,
        }
        resp = self._client.post("/api/v1/patients/unmerge", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def create_encounter(
        self,
        patient_id: str,
        encounter_date: str,
        encounter_type: str = "AMBULATORY",
        clinical_impression: Optional[str] = None,
        clinical_notes: Optional[str] = None,
        vitals: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Document consultation encounter for a patient."""
        payload = {
            "encounter_date": encounter_date,
            "encounter_type": encounter_type,
            "clinical_impression": clinical_impression,
            "clinical_notes": clinical_notes,
            "vitals": vitals,
        }
        resp = self._client.post(
            f"/api/v1/patients/{patient_id}/encounters",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def list_encounters(self, patient_id: str) -> List[Dict[str, Any]]:
        """List consultation encounters for a patient."""
        resp = self._client.get(
            f"/api/v1/patients/{patient_id}/encounters",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def reassign_encounter(
        self,
        encounter_id: str,
        target_patient_id: str,
        reason: str,
    ) -> Dict[str, Any]:
        """Transfer encounter assigned to the wrong patient."""
        payload = {
            "target_patient_id": target_patient_id,
            "reason": reason,
        }
        resp = self._client.post(
            f"/api/v1/encounters/{encounter_id}/reassign",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def sign_encounter(self, encounter_id: str) -> Dict[str, Any]:
        """Finalize and sign clinical encounter note (RMP only)."""
        resp = self._client.post(
            f"/api/v1/encounters/{encounter_id}/sign",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    # -------------------------------------------------------------------------
    # Domain: Medication Ledger & Imports (V2-P39)
    # -------------------------------------------------------------------------

    def get_patient_medications(
        self, patient_id: str, active_only: bool = False
    ) -> Dict[str, Any]:
        """Fetch chronological medication ledger for a patient."""
        params = {"active_only": active_only}
        resp = self._client.get(
            f"/api/v1/patients/{patient_id}/medications",
            params=params,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def record_medication_event(
        self, patient_id: str, event_payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Record an individual clinical medication event into patient ledger."""
        resp = self._client.post(
            f"/api/v1/patients/{patient_id}/medications",
            json=event_payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def preview_medication_import(
        self,
        csv_text: str,
        filename: str = "import.csv",
        field_mapping: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Analyze batch CSV import to preview row counts and proposed mappings."""
        payload = {
            "csv_text": csv_text,
            "filename": filename,
            "field_mapping": field_mapping,
        }
        resp = self._client.post(
            "/api/v1/medications/import/preview",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def execute_medication_import(
        self,
        csv_text: str,
        filename: str = "import.csv",
        idempotency_key: Optional[str] = None,
        field_mapping: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Commit batch medication CSV import with idempotent deduplication and quarantine."""
        payload = {
            "csv_text": csv_text,
            "filename": filename,
            "idempotency_key": idempotency_key,
            "field_mapping": field_mapping,
        }
        resp = self._client.post(
            "/api/v1/medications/import/execute",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def list_import_jobs(self) -> List[Dict[str, Any]]:
        """List all import jobs for tenant."""
        resp = self._client.get(
            "/api/v1/medications/import/jobs",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def get_import_job(self, job_id: str) -> Dict[str, Any]:
        """Fetch import job details including quarantined records."""
        resp = self._client.get(
            f"/api/v1/medications/import/jobs/{job_id}",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def download_medication_template(self) -> str:
        """Download standard medication import CSV template."""
        resp = self._client.get(
            "/api/v1/medications/template",
            headers=self._build_headers(),
        )
        return resp.text

    def reconcile_quarantine_record(
        self,
        quarantine_id: str,
        action: str,
        resolution_note: str,
        corrected_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Reconcile or dismiss a quarantined medication record."""
        payload = {
            "action": action,
            "resolution_note": resolution_note,
            "corrected_data": corrected_data,
        }
        resp = self._client.post(
            f"/api/v1/medications/quarantine/{quarantine_id}/reconcile",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    # ---------------------------------------------------------------------------
    # Clinician Dashboard, Review Queue & Non-Device CDS (V2-P40)
    # ---------------------------------------------------------------------------

    def get_review_queue(
        self,
        priority: Optional[str] = None,
        freshness: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Query the outpatient clinical review queue."""
        params: Dict[str, Any] = {}
        if priority:
            params["priority"] = priority
        if freshness:
            params["freshness"] = freshness
        if status:
            params["status"] = status
        if search:
            params["search"] = search

        resp = self._client.get(
            "/api/v1/dashboard/queue",
            params=params,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def get_pre_visit_summary(self, patient_id: str) -> Dict[str, Any]:
        """Fetch 30-second glanceable pre-consultation summary."""
        resp = self._client.get(
            f"/api/v1/patients/{patient_id}/pre-visit-summary",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def evaluate_cds(self, patient_id: str, force: bool = False) -> Dict[str, Any]:
        """Evaluate non-device CDS for a patient (ROLE_CLINICIAN_RMP only)."""
        payload = {"patient_id": patient_id, "force_reevaluation": force}
        resp = self._client.post(
            "/api/v1/cds/evaluate",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def acknowledge_cds_warning(
        self,
        warning_id: str,
        disposition: str,
        rationale: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Acknowledge or override a non-device CDS warning (ROLE_CLINICIAN_RMP only)."""
        payload = {"disposition": disposition, "clinical_rationale": rationale}
        resp = self._client.post(
            f"/api/v1/cds/warnings/{warning_id}/ack",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def update_queue_status(self, queue_id: str, status_value: str) -> Dict[str, Any]:
        """Update workflow status of a patient in the outpatient review queue."""
        payload = {"queue_status": status_value}
        resp = self._client.post(
            f"/api/v1/dashboard/queue/{queue_id}/status",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    # -------------------------------------------------------------------------
    # Domain: Clinical Review, Followup & Audit (V2-P41)
    # -------------------------------------------------------------------------

    def record_clinical_disposition(
        self,
        patient_id: str,
        disposition: str,
        clinical_rationale: Optional[str] = None,
        clinical_impression_notes: Optional[str] = None,
        followup_interval: str = "MONTHS_3",
        followup_actions: Optional[List[str]] = None,
        evaluation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Record formal clinical review disposition and care plan (ROLE_CLINICIAN_RMP only)."""
        payload = {
            "patient_id": patient_id,
            "disposition": disposition,
            "clinical_rationale": clinical_rationale,
            "clinical_impression_notes": clinical_impression_notes,
            "followup_interval": followup_interval,
            "followup_actions": followup_actions or [],
            "evaluation_id": evaluation_id,
        }
        resp = self._client.post(
            "/api/v1/clinical/reviews/disposition",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def get_clinical_review(self, review_id: str) -> Dict[str, Any]:
        """Fetch an audited clinical review record by ID."""
        resp = self._client.get(
            f"/api/v1/clinical/reviews/{review_id}",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def list_patient_clinical_reviews(self, patient_id: str) -> List[Dict[str, Any]]:
        """List historical clinical review records for a patient."""
        resp = self._client.get(
            f"/api/v1/patients/{patient_id}/clinical-reviews",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def export_clinical_review_report(self, review_id: str) -> Dict[str, Any]:
        """Export signed clinical review consultation report."""
        resp = self._client.get(
            f"/api/v1/clinical/reviews/{review_id}/export",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    # -------------------------------------------------------------------------
    # Domain: Patient Contribution PWA & Data Governance (V2-P42)
    # -------------------------------------------------------------------------

    def get_portal_overview(self, patient_id: Optional[str] = None) -> Dict[str, Any]:
        """Get patient personal health overview for responsive PWA."""
        params = {"patient_id": patient_id} if patient_id else {}
        resp = self._client.get("/api/v1/portal/overview", params=params, headers=self._build_headers())
        return self._handle_response(resp)

    def record_portal_vitals(
        self,
        patient_id: str,
        glucose_mg_dl: Optional[float] = None,
        meal_context: Optional[str] = None,
        systolic_bp: Optional[int] = None,
        diastolic_bp: Optional[int] = None,
        pulse_bpm: Optional[int] = None,
        weight_kg: Optional[float] = None,
        symptoms: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Record patient self-reported vitals or capillary blood glucose."""
        payload = {
            "patient_id": patient_id,
            "glucose_mg_dl": glucose_mg_dl,
            "meal_context": meal_context,
            "systolic_bp": systolic_bp,
            "diastolic_bp": diastolic_bp,
            "pulse_bpm": pulse_bpm,
            "weight_kg": weight_kg,
            "symptoms": symptoms,
        }
        resp = self._client.post("/api/v1/portal/vitals", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def list_portal_vitals(self, patient_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """List historical patient-reported vitals."""
        params = {"limit": limit}
        if patient_id:
            params["patient_id"] = patient_id
        resp = self._client.get("/api/v1/portal/vitals", params=params, headers=self._build_headers())
        return self._handle_response(resp)

    def record_portal_adherence(
        self,
        patient_id: str,
        medication_name: str,
        adherence_status: str,
        scheduled_time: Optional[str] = None,
        actual_taken_time: Optional[str] = None,
        dose_taken_mg: Optional[float] = None,
        reason_if_missed: Optional[str] = None,
        side_effects_reported: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Record Tier 4 self-reported medication adherence."""
        payload = {
            "patient_id": patient_id,
            "medication_name": medication_name,
            "adherence_status": adherence_status,
            "scheduled_time": scheduled_time,
            "actual_taken_time": actual_taken_time,
            "dose_taken_mg": dose_taken_mg,
            "reason_if_missed": reason_if_missed,
            "side_effects_reported": side_effects_reported,
        }
        resp = self._client.post("/api/v1/portal/medications/adherence", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def list_portal_adherence(self, patient_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """List historical adherence logs."""
        params = {"limit": limit}
        if patient_id:
            params["patient_id"] = patient_id
        resp = self._client.get("/api/v1/portal/medications/adherence", params=params, headers=self._build_headers())
        return self._handle_response(resp)

    def upload_portal_document(
        self,
        patient_id: str,
        document_name: str,
        document_type: str,
        mime_type: str,
        file_bytes_base64: str,
        lab_date: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Upload diagnostic report or scan."""
        payload = {
            "patient_id": patient_id,
            "document_name": document_name,
            "document_type": document_type,
            "mime_type": mime_type,
            "file_bytes_base64": file_bytes_base64,
            "lab_date": lab_date,
            "notes": notes,
        }
        resp = self._client.post("/api/v1/portal/documents/upload", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def list_portal_documents(self, patient_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List uploaded documents."""
        params = {"patient_id": patient_id} if patient_id else {}
        resp = self._client.get("/api/v1/portal/documents", params=params, headers=self._build_headers())
        return self._handle_response(resp)

    def get_portal_consent(self, patient_id: Optional[str] = None) -> Dict[str, Any]:
        """Get DPDP consent preferences."""
        params = {"patient_id": patient_id} if patient_id else {}
        resp = self._client.get("/api/v1/portal/consent", params=params, headers=self._build_headers())
        return self._handle_response(resp)

    def update_portal_consent(
        self,
        purpose_b_testing_reminders: bool,
        purpose_c_research_anonymized: bool,
        caregiver_access_permitted: bool = False,
        caregiver_name: Optional[str] = None,
        caregiver_phone_e164: Optional[str] = None,
        patient_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update DPDP consent preferences."""
        payload = {
            "purpose_b_testing_reminders": purpose_b_testing_reminders,
            "purpose_c_research_anonymized": purpose_c_research_anonymized,
            "caregiver_access_permitted": caregiver_access_permitted,
            "caregiver_name": caregiver_name,
            "caregiver_phone_e164": caregiver_phone_e164,
        }
        params = {"patient_id": patient_id} if patient_id else {}
        resp = self._client.post("/api/v1/portal/consent", json=payload, params=params, headers=self._build_headers())
        return self._handle_response(resp)

    # =========================================================================
    # Inference Gateway & Shadow Mode Methods (V2-P43)
    # =========================================================================

    def get_model_info(self) -> Dict[str, Any]:
        """Retrieve frozen champion model specifications, calibrator, and status."""
        resp = self._client.get("/api/v1/inference/model-info", headers=self._build_headers())
        return self._handle_response(resp)

    def predict_inference(
        self,
        patient_id: Optional[str] = None,
        custom_features: Optional[Dict[str, Any]] = None,
        shadow_mode: bool = True,
    ) -> Dict[str, Any]:
        """Invoke model inference with data sufficiency gate and conformal set."""
        payload = {
            "patient_id": patient_id,
            "custom_features": custom_features,
            "shadow_mode": shadow_mode,
        }
        resp = self._client.post("/api/v1/inference/predict", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def trigger_shadow_inference(
        self,
        patient_id: Optional[str] = None,
        custom_features: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Trigger background shadow inference for an encounter; creates zero-PHI shadow log entry."""
        payload = {
            "patient_id": patient_id,
            "custom_features": custom_features,
            "shadow_mode": True,
        }
        resp = self._client.post("/api/v1/inference/shadow/trigger", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def list_shadow_logs(
        self,
        limit: int = 50,
        clinical_tier: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve scrubbed zero-PHI shadow inference logs."""
        params: Dict[str, Any] = {"limit": limit}
        if clinical_tier:
            params["clinical_tier"] = clinical_tier
        resp = self._client.get("/api/v1/inference/shadow/logs", params=params, headers=self._build_headers())
        return self._handle_response(resp)

    def get_shadow_concordance(self) -> Dict[str, Any]:
        """Get live concordance analytics between shadow model and clinician reviews."""
        resp = self._client.get("/api/v1/inference/shadow/concordance", headers=self._build_headers())
        return self._handle_response(resp)

    def toggle_circuit_breaker(self, active: bool) -> Dict[str, Any]:
        """Toggle inference circuit breaker to test resilient fallback."""
        payload = {"active": active}
        resp = self._client.post("/api/v1/inference/circuit-breaker/toggle", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    # =========================================================================
    # Interoperability: FHIR R4 & ABDM Methods (V2-P44)
    # =========================================================================

    def get_abdm_status(self) -> Dict[str, Any]:
        """Retrieve ABDM milestone status and non-certification disclaimer."""
        resp = self._client.get("/api/v1/interop/abdm/status", headers=self._build_headers())
        return self._handle_response(resp)

    def export_fhir_patient(self, patient_id: str) -> Dict[str, Any]:
        """Export patient demographic record as NRCeS FHIR R4 Patient."""
        resp = self._client.get(f"/api/v1/interop/fhir/patient/{patient_id}", headers=self._build_headers())
        return self._handle_response(resp)

    def export_patient_fhir_bundle(self, patient_id: str) -> Dict[str, Any]:
        """Export longitudinal record as NRCeS FHIR R4 Document Bundle."""
        resp = self._client.get(f"/api/v1/interop/fhir/patient/{patient_id}/bundle", headers=self._build_headers())
        return self._handle_response(resp)

    def validate_fhir_resource(self, resource: Dict[str, Any]) -> Dict[str, Any]:
        """Validate any FHIR resource against NRCeS NDHM profiles."""
        payload = {"resource": resource}
        resp = self._client.post("/api/v1/interop/fhir/validate", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def verify_abha(self, abha_id: str) -> Dict[str, Any]:
        """Simulate ABDM M1 ABHA address or 14-digit number verification."""
        payload = {"abha_id": abha_id}
        resp = self._client.post("/api/v1/interop/abdm/m1/verify-abha", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    def discover_hip_patient(
        self,
        patient_phone: str,
        patient_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Simulate ABDM M2 HIP patient discovery."""
        payload = {"patient_phone": patient_phone, "patient_name": patient_name}
        resp = self._client.post("/api/v1/interop/abdm/m2/hip/discover", json=payload, headers=self._build_headers())
        return self._handle_response(resp)

    # =========================================================================
    # Security, DPDP Retention & Disaster Recovery Methods (V2-P45)
    # =========================================================================

    def execute_cryptographic_dissociation(
        self,
        patient_id: str,
        withdrawal_reason: str,
        confirm_phrase: str = "CONFIRM_PERMANENT_DISSOCIATION",
    ) -> Dict[str, Any]:
        """Execute DPDP Section 12 Two-Phase Cryptographic Dissociation."""
        payload = {
            "patient_id": patient_id,
            "withdrawal_reason": withdrawal_reason,
            "confirm_phrase": confirm_phrase,
        }
        resp = self._client.post(
            "/api/v1/security/retention/dissociate",
            json=payload,
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def get_patient_retention_status(self, patient_id: str) -> Dict[str, Any]:
        """Fetch DPDP and statutory retention policy standing for a patient."""
        resp = self._client.get(
            f"/api/v1/security/retention/{patient_id}",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def create_sovereign_backup(self) -> Dict[str, Any]:
        """Trigger encrypted sovereign cloud backup in Zoho Indian Storage."""
        resp = self._client.post(
            "/api/v1/security/dr/backup",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def execute_restore_drill(self, backup_id: str) -> Dict[str, Any]:
        """Execute automated disaster recovery restore drill from a backup."""
        resp = self._client.post(
            f"/api/v1/security/dr/restore-drill/{backup_id}",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def list_sovereign_backups(self) -> List[Dict[str, Any]]:
        """List encrypted sovereign backups for the caller tenant."""
        resp = self._client.get(
            "/api/v1/security/dr/backups",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def get_access_review(self) -> Dict[str, Any]:
        """Generate formal quarterly least-privilege access review audit."""
        resp = self._client.get(
            "/api/v1/security/access-review",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def reset_rate_limiters(self) -> Dict[str, Any]:
        """Operational reset of sliding-window rate limiters."""
        resp = self._client.post(
            "/api/v1/security/rate-limit/reset",
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def close(self) -> None:
        """Close underlying HTTP transport if applicable."""
        if hasattr(self._client, "close"):
            self._client.close()

    def __enter__(self) -> "MindDmClient":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
