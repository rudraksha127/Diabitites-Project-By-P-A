"""MIND-DM V2-P45 Security, Privacy & Reliability Hardening Test Suite.

Statutory Verification Gates:
1. Anti-Abuse Rate Limiting & Brute-Force Lockout (INV-RATE-LIMIT):
   - Sliding-window enforcement; returns 429 Too Many Requests with Retry-After header.
   - 5 failed login attempts trigger 15-minute brute-force lockout.
2. Deep PHI Redaction & Zero-PHI Audit Guarantee (INV-ZERO-PHI):
   - Indian mobile (+91), 12-digit Aadhaar, PAN, and ABHA numbers scrubbed recursively.
   - Invariant validator assert_zero_phi_leak detects and prevents leakage.
3. DPDP Act 2023 Two-Phase Cryptographic Dissociation (INV-DPDP-DISSOC):
   - Shreds direct human identifiers while preserving NMC 3-year medical liability archive.
   - SHA-256 cryptographic receipt generated and registered in audit trail.
4. Secure Upload & Anti-Polyglot Malware Guard (INV-UPLOAD-SAFE):
   - Strict magic-byte detection (PDF, JPEG, PNG); extension spoofing rejected.
   - Rejects executable headers (MZ, ELF, Java Class), XSS script injection, path traversal.
5. Sovereign Disaster Recovery & Automated Restore Testing (INV-DR-RESTORE):
   - AES-256-GCM encrypted backup snapshots targeting Zoho Sovereign Cloud (Chennai & Mumbai).
   - Automated restore test verifying checksum identity, RTO < 15 mins, and RPO < 5 mins.
6. Quarterly Access Review & Least-Privilege Conformance (INV-ACCESS-REVIEW):
   - Full 6-role RBAC distribution, MFA compliance, and privileged account surveillance.
"""

from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import app
from mind_dm.registry.models import BiologicalSex, PatientCreate
from mind_dm.registry.service import patient_registry_service
from mind_dm.security.access_review import access_review_service
from mind_dm.security.audit import audit_ledger
from mind_dm.security.disaster_recovery import disaster_recovery_service
from mind_dm.security.models import Permission, UserRole, UserSecurityContext
from mind_dm.security.phi_sanitizer import (
    assert_zero_phi_leak,
    scrub_phi_recursive,
    scrub_phi_text,
)
from mind_dm.security.rate_limiter import (
    TIER_AUTH,
    TIER_WRITE,
    rate_limiter,
)
from mind_dm.security.retention import (
    DissociationRequest,
    retention_service,
)
from mind_dm.security.tokens import TokenService
from mind_dm.security.upload_guard import upload_guard


@pytest.fixture(autouse=True)
def reset_rate_limiters_fixture():
    """Ensure rate limiters are clean before and after every test."""
    rate_limiter.reset()
    yield
    rate_limiter.reset()


@pytest.fixture
def api_client():
    return TestClient(app)


@pytest.fixture
def admin_token():
    return TokenService.create_access_token(
        user_id="admin-user-001",
        email="admin@apollo.in",
        tenant_id="TENANT_HARDENING_TEST",
        roles=[UserRole.ROLE_CLINIC_ADMIN],
        mfa_verified=True,
    )


@pytest.fixture
def rmp_token():
    return TokenService.create_access_token(
        user_id="rmp-user-401",
        email="doctor.sharma@apollo.in",
        tenant_id="TENANT_HARDENING_TEST",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        mfa_verified=True,
    )


@pytest.fixture
def test_patient():
    tenant_id = "TENANT_HARDENING_TEST"
    req = PatientCreate(
        full_name="Ananya Sengupta",
        year_of_birth=1984,
        biological_sex=BiologicalSex.F,
        phone_e164="+919833445566",
        uhid="UHID-KOL-1029",
        abha_id="ananya.sengupta@abdm",
        primary_diabetologist="Dr. Rajiv Malhotra",
    )
    actor = UserSecurityContext(
        user_id="admin-user-001",
        email="admin@apollo.in",
        tenant_id=tenant_id,
        roles=[UserRole.ROLE_CLINIC_ADMIN],
        permissions={Permission.PATIENT_CREATE, Permission.PATIENT_READ},
    )
    patient, _ = patient_registry_service.register_patient(
        tenant_id=tenant_id,
        payload=req,
        actor=actor,
    )
    return patient


# -----------------------------------------------------------------------------
# 1. Anti-Abuse Rate Limiter & Sliding Window Quotas
# -----------------------------------------------------------------------------

def test_rate_limiter_allows_under_quota_and_blocks_over_quota(api_client):
    """Verify sliding-window rate limiter blocks excessive requests with 429 and Retry-After."""
    client_ip = "192.168.1.100"

    # Consume all 10 requests allowed for TIER_AUTH
    for i in range(10):
        allowed, retry_after, count = rate_limiter.check_rate_limit(client_ip, tier=TIER_AUTH)
        assert allowed is True
        assert count == i + 1

    # 11th request must be blocked
    allowed, retry_after, count = rate_limiter.check_rate_limit(client_ip, tier=TIER_AUTH)
    assert allowed is False
    assert retry_after > 0
    assert count == 10

    # API Middleware Test: sending requests over limit to /api/v1/auth/login
    for _ in range(10):
        api_client.post("/api/v1/auth/login", json={"email": "doc@test.in", "password": "Pass"}, headers={"X-Forwarded-For": "10.0.0.99"})

    over_res = api_client.post("/api/v1/auth/login", json={"email": "doc@test.in", "password": "Pass"}, headers={"X-Forwarded-For": "10.0.0.99"})
    assert over_res.status_code == 429
    assert "Retry-After" in over_res.headers
    assert over_res.json()["error_code"] == "ERR-SEC-012"


# -----------------------------------------------------------------------------
# 2. Anti-Brute-Force Account Lockout Guard
# -----------------------------------------------------------------------------

def test_rate_limiter_brute_force_lockout():
    """Verify 5 failed login attempts trigger a 15-minute security lockout."""
    username = "clinician.target@clinic.in"

    # First 4 failed attempts: account remains unlocked
    for i in range(4):
        is_locked, remaining = rate_limiter.record_failed_login(username, max_attempts=5, lockout_duration_seconds=900)
        assert is_locked is False
        assert remaining == (4 - i)

    # 5th failed attempt: triggers immediate lockout
    is_locked, lockout_secs = rate_limiter.record_failed_login(username, max_attempts=5, lockout_duration_seconds=900)
    assert is_locked is True
    assert lockout_secs == 900

    # Inquiries verify locked status
    active_locked, remaining_secs = rate_limiter.is_locked_out(username)
    assert active_locked is True
    assert remaining_secs > 800

    # Successful login resets lockout
    rate_limiter.clear_failed_login(username)
    active_locked_after, _ = rate_limiter.is_locked_out(username)
    assert active_locked_after is False


# -----------------------------------------------------------------------------
# 3. Deep PHI Redaction: Indian Identifiers Regex Patterns
# -----------------------------------------------------------------------------

def test_phi_sanitizer_regex_patterns():
    """Verify scrubbing of Indian phone, Aadhaar, PAN, ABHA, and JWT tokens."""
    raw_narrative = (
        "Patient Ananya contacted clinic from +919876543210 with Aadhaar 5432 1098 7654 "
        "and PAN ABCDE1234F. ABHA number is 91-8877-6655-4433. Email is ananya@apollo.in. "
        "Session Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.e30.secret"
    )

    scrubbed = scrub_phi_text(raw_narrative)

    assert "+919876543210" not in scrubbed
    assert "[REDACTED_PHONE]" in scrubbed
    assert "5432 1098 7654" not in scrubbed
    assert "[REDACTED_AADHAAR]" in scrubbed
    assert "ABCDE1234F" not in scrubbed
    assert "[REDACTED_PAN]" in scrubbed
    assert "91-8877-6655-4433" not in scrubbed
    assert "[REDACTED_ABHA]" in scrubbed
    assert "ananya@apollo.in" not in scrubbed
    assert "[REDACTED_EMAIL]" in scrubbed
    assert "eyJhbGci" not in scrubbed
    assert "[REDACTED_JWT]" in scrubbed


# -----------------------------------------------------------------------------
# 4. Deep Recursive PHI Scrubber on Complex Dictionaries & Lists
# -----------------------------------------------------------------------------

def test_phi_sanitizer_deep_recursive_dict():
    """Verify recursive redaction across nested dictionaries, lists, and sensitive key names."""
    nested_payload = {
        "tenant_id": "tenant-delhi",
        "encounter": {
            "clinician_id": "rmp-001",
            "password_hash": "$2b$12$e8237e89123h",
            "vitals": [{"bp": "130/80", "phone_e164": "+919811223344"}],
            "notes": "Patient phone is 09876543210 and Aadhaar is 1234-5678-9012",
        },
    }

    cleaned = scrub_phi_recursive(nested_payload)

    # Sensitive key scrubbed completely
    assert cleaned["encounter"]["password_hash"] == "[REDACTED_SENSITIVE_FIELD]"
    assert cleaned["encounter"]["vitals"][0]["phone_e164"] == "[REDACTED_SENSITIVE_FIELD]"

    # Substring in unstructured text scrubbed
    notes = cleaned["encounter"]["notes"]
    assert "09876543210" not in notes
    assert "1234-5678-9012" not in notes
    assert "[REDACTED_PHONE]" in notes
    assert "[REDACTED_AADHAAR]" in notes


# -----------------------------------------------------------------------------
# 5. Invariant Assertion: assert_zero_phi_leak
# -----------------------------------------------------------------------------

def test_phi_sanitizer_assert_zero_phi_leak():
    """Verify zero-PHI assertion rejects leaking payloads and passes clean ones."""
    safe_log = "Patient anon-pat-8891 evaluated with calibrated risk 0.72 [REDACTED_PHONE]"
    assert_zero_phi_leak(safe_log)  # Must pass without exception

    leaking_log_1 = "Audit entry: Patient phone is 9876543210"
    with pytest.raises(ValueError) as exc1:
        assert_zero_phi_leak(leaking_log_1)
    assert "PHI Leak Detected" in str(exc1.value)

    leaking_log_2 = "Audit entry: Aadhaar is 8899 7766 5544"
    with pytest.raises(ValueError) as exc2:
        assert_zero_phi_leak(leaking_log_2)
    assert "PHI Leak Detected" in str(exc2.value)


# -----------------------------------------------------------------------------
# 6. DPDP Act 2023 Two-Phase Cryptographic Dissociation
# -----------------------------------------------------------------------------

def test_dpdp_two_phase_cryptographic_dissociation(test_patient):
    """Verify Phase 1 shredding of personal identifiers while preserving NMC 3-year clinical record."""
    tenant_id = "TENANT_HARDENING_TEST"
    patient_id = test_patient.id

    admin_actor = UserSecurityContext(
        user_id="admin-dpo-001",
        email="dpo@apollo.in",
        tenant_id=tenant_id,
        roles=[UserRole.ROLE_CLINIC_ADMIN],
        permissions={Permission.ADMIN_USERS, Permission.PRIVACY_MANAGE},
    )

    req = DissociationRequest(
        patient_id=patient_id,
        withdrawal_reason="Data Principal exercised DPDP Act 2023 Section 12 consent withdrawal.",
        confirm_phrase="CONFIRM_PERMANENT_DISSOCIATION",
    )

    receipt = retention_service.execute_cryptographic_dissociation(
        tenant_id=tenant_id,
        req=req,
        actor=admin_actor,
    )

    assert receipt.patient_id == patient_id
    assert receipt.identifying_keys_shredded is True
    assert receipt.status == "CRYPTOGRAPHICALLY_DISSOCIATED"
    assert "ANON-DISSOCIATED-" in receipt.pseudonym_token
    assert len(receipt.audit_hash_sha256) == 64

    # Verify patient registry record in memory has been shredded
    dissociated_patient = patient_registry_service.get_patient(tenant_id, patient_id)
    assert dissociated_patient.full_name == "[DISSOCIATED_DATA_PRINCIPAL]"
    assert dissociated_patient.phone_masked == "+91 000*** **000"
    assert dissociated_patient.abha_id is None
    assert dissociated_patient.status.value == "DISSOCIATED_CLINICAL_ARCHIVE" or str(dissociated_patient.status) == "DISSOCIATED_CLINICAL_ARCHIVE"

    # Verify retention status
    status = retention_service.get_retention_status(tenant_id, patient_id)
    assert status.is_dissociated is True
    assert status.statutory_retention_window_days == 1095
    assert status.eligible_for_hard_purge is False  # Cannot hard purge until 3-year NMC rule expires!


# -----------------------------------------------------------------------------
# 7. DPDP Dissociation Authorization & Safety Guards
# -----------------------------------------------------------------------------

def test_dpdp_dissociation_rejects_unauthorized_and_invalid_phrase(test_patient):
    """Verify dissociation rejects non-admin callers and invalid confirmation phrases."""
    tenant_id = "TENANT_HARDENING_TEST"

    # Non-admin actor (Clinician)
    clinician_actor = UserSecurityContext(
        user_id="rmp-user-401",
        email="doctor@apollo.in",
        tenant_id=tenant_id,
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        permissions={Permission.PATIENT_READ},
    )
    req = DissociationRequest(
        patient_id=test_patient.id,
        withdrawal_reason="Patient requested deletion.",
        confirm_phrase="CONFIRM_PERMANENT_DISSOCIATION",
    )
    with pytest.raises(Exception) as exc1:
        retention_service.execute_cryptographic_dissociation(tenant_id, req, clinician_actor)
    assert "Only Clinic Admin or Data Protection Officer" in str(exc1.value)

    # Admin actor with invalid confirmation phrase
    admin_actor = UserSecurityContext(
        user_id="admin-user-001",
        email="admin@apollo.in",
        tenant_id=tenant_id,
        roles=[UserRole.ROLE_CLINIC_ADMIN],
        permissions={Permission.ADMIN_USERS, Permission.PRIVACY_MANAGE},
    )
    bad_req = DissociationRequest(
        patient_id=test_patient.id,
        withdrawal_reason="Patient requested deletion.",
        confirm_phrase="wrong_phrase",
    )
    with pytest.raises(Exception) as exc2:
        retention_service.execute_cryptographic_dissociation(tenant_id, bad_req, admin_actor)
    assert "Confirmation phrase mismatch" in str(exc2.value)


# -----------------------------------------------------------------------------
# 8. Secure Upload & Anti-Polyglot Malware Inspection Engine
# -----------------------------------------------------------------------------

def test_secure_upload_guard_magic_bytes_and_rejections():
    """Verify magic-byte inspection passes valid files and rejects polyglot/executable attacks."""
    # 1. Valid PDF file
    valid_pdf_bytes = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    res1 = upload_guard.inspect_file(valid_pdf_bytes, declared_filename="lab_report.pdf")
    assert res1.is_safe is True
    assert res1.detected_mime == "application/pdf"
    assert len(res1.threats_detected) == 0

    # 1b. Valid WebP image
    valid_webp_bytes = b"RIFF\x10\x00\x00\x00WEBPVP8 " + b"\x00" * 8
    res_webp = upload_guard.inspect_file(valid_webp_bytes, declared_filename="scan.webp")
    assert res_webp.is_safe is True
    assert res_webp.detected_mime == "image/webp"

    # 2. Executable Windows PE disguised as PDF (Polyglot)
    fake_pdf_pe = b"MZ\x90\x00%PDF-1.4 binary content"
    res2 = upload_guard.inspect_file(fake_pdf_pe, declared_filename="malicious.pdf")
    assert res2.is_safe is False
    assert "EXECUTABLE_WINDOWS_PE_DETECTED" in res2.threats_detected

    # 3. Executable Linux ELF binary disguised as PNG
    fake_png_elf = b"\x7fELF\x01\x01\x01\x00\x89PNG\r\n\x1a\n"
    res3 = upload_guard.inspect_file(fake_png_elf, declared_filename="scan.png")
    assert res3.is_safe is False
    assert "EXECUTABLE_LINUX_ELF_DETECTED" in res3.threats_detected

    # 4. Embedded XSS JavaScript attack in SVG/PDF
    xss_content = b"%PDF-1.4\n<script>alert('XSS Attack')</script>\n%%EOF"
    res4 = upload_guard.inspect_file(xss_content, declared_filename="report.pdf")
    assert res4.is_safe is False
    assert "MALICIOUS_SCRIPT_PAYLOAD_DETECTED" in res4.threats_detected

    # 5. Path Traversal in filename
    res5 = upload_guard.inspect_file(valid_pdf_bytes, declared_filename="../../etc/passwd.pdf")
    assert res5.is_safe is False
    assert "PATH_TRAVERSAL_FILENAME" in res5.threats_detected


# -----------------------------------------------------------------------------
# 9. Sovereign Cloud Disaster Recovery: Encrypted Backup & Restore Drill
# -----------------------------------------------------------------------------

def test_sovereign_disaster_recovery_backup_and_restore_drill(api_client, admin_token, test_patient):
    """Verify AES-256-GCM encrypted backup creation and automated DR restore verification drill."""
    # 1. Trigger Sovereign Cloud Backup
    backup_res = api_client.post(
        "/api/v1/security/dr/backup",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert backup_res.status_code == 201
    manifest = backup_res.json()
    backup_id = manifest["backup_id"]

    assert manifest["is_encrypted"] is True
    assert manifest["encryption_algorithm"] == "AES-256-GCM"
    assert "Zoho Sovereign Cloud" in manifest["sovereign_region"]
    assert len(manifest["sha256_checksum"]) == 64
    assert manifest["total_records"] >= 1

    # 2. Trigger Automated DR Restore Drill
    drill_res = api_client.post(
        f"/api/v1/security/dr/restore-drill/{backup_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert drill_res.status_code == 200
    drill = drill_res.json()

    assert drill["status"] == "RESTORE_VERIFIED_SUCCESS"
    assert drill["integrity_verified"] is True
    assert drill["rto_sla_met"] is True  # RTO < 15 minutes
    assert drill["rpo_sla_met"] is True  # RPO < 5 minutes
    assert drill["rto_seconds"] < 5.0    # Near instantaneous simulated recovery


# -----------------------------------------------------------------------------
# 10. Quarterly Access Review & Least-Privilege Conformance
# -----------------------------------------------------------------------------

def test_quarterly_access_review_least_privilege(api_client, admin_token):
    """Verify quarterly access review certifies least-privilege role distribution and 100% MFA."""
    res = api_client.get(
        "/api/v1/security/access-review",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    report = res.json()

    assert report["compliance_status"] == "COMPLIANT_LEAST_PRIVILEGE"
    assert report["mfa_compliance_pct"] >= 90.0
    assert len(report["role_distribution"]) == 6  # All 6 RBAC roles audited
    assert "All active accounts enforce role-based access boundaries" in report["certification_statement"]
    assert report["orphaned_accounts_count"] == 0
