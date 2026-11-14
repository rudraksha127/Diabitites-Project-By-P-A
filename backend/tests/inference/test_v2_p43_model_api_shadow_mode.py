"""MIND-DM V2-P43 Model API & Shadow-Mode Integration Test Suite.

Statutory Verification Gates:
1. Pinned Model Card Integrity (INV-MODEL-PIN):
   - Pin version `v2.0-parsimonious-catboost-trial01`
   - Hash `SHA256:d82e14a87b1c349e5d9c0e2a3f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b`
   - Temperature scaling T = 0.849, conformal alpha = 0.10
2. Resilient Fallback & Availability (INV-AVAIL):
   - Circuit breaker forces deterministic clinical heuristic fallback without 500 error.
   - Sub-50ms latency SLA preserved under load.
3. Zero-PHI Shadow Audit Logging (INV-SHADOW-PHI):
   - Salted HMAC-SHA256 pseudonymization. Zero names, phones, Aadhaar in shadow logs.
4. Conformal Prediction & Data Sufficiency Gate (BR-CDS-002, BR-CDS-003):
   - Guaranteed coverage bounds; automatic abstention on sparse (<2 visits) or stale (>540d) data.
5. Concordance Tracking:
   - Live synchronization between treating physician disposition and shadow log entries.
6. Strict ABAC / RBAC Security & Non-Causal Vocabulary:
   - Role boundaries enforced; zero causal assertions permitted.
"""

import pytest
from fastapi.testclient import TestClient

from mind_dm.api.app import app
from mind_dm.clinical.models import ClinicalTier, SufficiencyStatus
from mind_dm.inference.models import (
    ConcordanceStatus,
    FeatureVectorInput,
    ModelOperationalMode,
)
from mind_dm.inference.service import inference_gateway_service
from mind_dm.security.models import UserRole, UserSecurityContext
from mind_dm.security.tokens import TokenService


@pytest.fixture
def api_client():
    return TestClient(app)


@pytest.fixture
def rmp_token():
    return TokenService.create_access_token(
        user_id="rmp-user-401",
        email="doctor.sharma@apollo.in",
        tenant_id="tenant-apollo-delhi",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        mfa_verified=True,
    )


@pytest.fixture
def admin_token():
    return TokenService.create_access_token(
        user_id="admin-user-001",
        email="admin@apollo.in",
        tenant_id="tenant-apollo-delhi",
        roles=[UserRole.ROLE_CLINIC_ADMIN],
        mfa_verified=True,
    )


@pytest.fixture
def patient_token():
    return TokenService.create_access_token(
        user_id="pat-pwa-user-881",
        email="patient@gmail.com",
        tenant_id="tenant-apollo-delhi",
        roles=[UserRole.ROLE_PATIENT_VIEWER],
        mfa_verified=True,
    )


def test_pinned_model_metadata_integrity(api_client, rmp_token):
    """Test Gate 1: Pinned champion model metadata and hyperparameter hash."""
    headers = {"Authorization": f"Bearer {rmp_token}"}
    resp = api_client.get("/api/v1/inference/model-info", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["model_version"] == "v2.0-parsimonious-catboost-trial01"
    assert data["hyperparameter_hash"] == "SHA256:d82e14a87b1c349e5d9c0e2a3f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b"
    assert data["calibration_temperature"] == 0.849
    assert data["conformal_alpha"] == 0.10
    assert data["conformal_coverage_guarantee_pct"] == 90.0
    assert data["cutoff_thresholds"]["red_alert"] == 0.75
    assert data["cutoff_thresholds"]["amber_lower"] == 0.10
    assert data["feature_count"] == 36
    assert len(data["feature_names"]) == 36
    assert data["operational_mode"] == ModelOperationalMode.SHADOW_MODE.value
    assert "Non-Device Clinical Decision Support" in data["regulatory_classification"]


def test_model_inference_evaluation_and_conformal_bounds(api_client, rmp_token):
    """Test Gate 2: In-process inference with calibrated risk, conformal set, and non-causal explanation."""
    headers = {"Authorization": f"Bearer {rmp_token}"}

    # High-risk profile: high HbA1c, upward drift, primary non-adherent
    high_risk_features = FeatureVectorInput(
        baseline_hba1c=9.2,
        mean_fasting_glucose=210.0,
        hba1c_drift_pre_index=0.85,
        is_primary_non_adherent=1.0,
        adherence_posterior_mean=0.35,
        pre_index_visit_count=4.0,
        mean_inter_visit_days=45.0,
    ).model_dump()

    resp = api_client.post(
        "/api/v1/inference/predict",
        json={"custom_features": high_risk_features, "shadow_mode": True},
        headers=headers,
    )
    assert resp.status_code == 200
    res = resp.json()

    assert res["clinical_tier"] == ClinicalTier.RED.value
    assert res["calibrated_risk_score"] >= 0.75
    assert res["is_sufficient"] is True
    assert 1 in res["conformal_prediction_set"]
    assert res["latency_ms"] < 50.0  # Latency SLA
    assert res["is_fallback"] is False
    assert res["is_diagnostic"] is False
    assert len(res["top_attributions"]) == 4

    # Low-risk profile: controlled HbA1c, negative drift, high adherence
    low_risk_features = FeatureVectorInput(
        baseline_hba1c=6.4,
        mean_fasting_glucose=112.0,
        hba1c_drift_pre_index=-0.25,
        is_primary_non_adherent=0.0,
        adherence_posterior_mean=0.92,
        pre_index_visit_count=3.0,
        mean_inter_visit_days=60.0,
    ).model_dump()

    resp_low = api_client.post(
        "/api/v1/inference/predict",
        json={"custom_features": low_risk_features, "shadow_mode": True},
        headers=headers,
    )
    assert resp_low.status_code == 200
    res_low = resp_low.json()

    assert res_low["clinical_tier"] == ClinicalTier.GREEN.value
    assert res_low["calibrated_risk_score"] < 0.10
    assert 0 in res_low["conformal_prediction_set"]


def test_data_sufficiency_abstention_interception(api_client, rmp_token):
    """Test Gate 3: Automatic model abstention under BR-CDS-003 sparse or stale data."""
    headers = {"Authorization": f"Bearer {rmp_token}"}

    # Case A: Sparse encounters (< 2 visits)
    sparse_features = FeatureVectorInput(
        pre_index_visit_count=1.0,  # Below threshold
        mean_inter_visit_days=30.0,
    ).model_dump()

    resp_sparse = api_client.post(
        "/api/v1/inference/predict",
        json={"custom_features": sparse_features},
        headers=headers,
    )
    assert resp_sparse.status_code == 200
    data_sparse = resp_sparse.json()
    assert data_sparse["is_sufficient"] is False
    assert data_sparse["clinical_tier"] == ClinicalTier.ABSTAINED.value
    assert data_sparse["data_sufficiency_status"] == SufficiencyStatus.SPARSE_DATA.value
    assert any("visit count" in r.lower() for r in data_sparse["abstention_reasons"])

    # Case B: Stale observation span (> 540 days)
    stale_features = FeatureVectorInput(
        pre_index_visit_count=3.0,
        mean_inter_visit_days=250.0,  # 3 * 250 = 750 days > 540 days
    ).model_dump()

    resp_stale = api_client.post(
        "/api/v1/inference/predict",
        json={"custom_features": stale_features},
        headers=headers,
    )
    assert resp_stale.status_code == 200
    data_stale = resp_stale.json()
    assert data_stale["is_sufficient"] is False
    assert data_stale["clinical_tier"] == ClinicalTier.ABSTAINED.value
    assert data_stale["data_sufficiency_status"] == SufficiencyStatus.STALE_DATA.value
    assert any("540 days" in r for r in data_stale["abstention_reasons"])


def test_circuit_breaker_and_resilient_fallback(api_client, admin_token, rmp_token):
    """Test Gate 4: Resilient fallback under maintenance / circuit breaker outage."""
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    rmp_headers = {"Authorization": f"Bearer {rmp_token}"}

    try:
        # 1. Admin trips circuit breaker
        trip_resp = api_client.post(
            "/api/v1/inference/circuit-breaker/toggle",
            json={"active": True},
            headers=admin_headers,
        )
        assert trip_resp.status_code == 200
        assert trip_resp.json()["circuit_breaker_active"] is True

        # 2. RMP calls inference while breaker is active -> must NOT crash with 500
        features = FeatureVectorInput(
            baseline_hba1c=8.8,
            mean_fasting_glucose=195.0,
            pre_index_visit_count=3.0,
            mean_inter_visit_days=60.0,
        ).model_dump()

        eval_resp = api_client.post(
            "/api/v1/inference/predict",
            json={"custom_features": features},
            headers=rmp_headers,
        )
        assert eval_resp.status_code == 200
        data = eval_resp.json()

        # Confirms graceful clinical heuristic fallback
        assert data["is_fallback"] is True
        assert "circuit breaker" in data["fallback_reason"].lower()
        assert data["clinical_tier"] == ClinicalTier.RED.value
        assert data["latency_ms"] < 50.0

    finally:
        # Reset breaker
        api_client.post(
            "/api/v1/inference/circuit-breaker/toggle",
            json={"active": False},
            headers=admin_headers,
        )


def test_zero_phi_shadow_audit_logging(api_client, rmp_token):
    """Test Gate 5: Shadow execution logs contain zero raw PHI and use HMAC-SHA256 pseudonyms."""
    headers = {"Authorization": f"Bearer {rmp_token}"}

    # Trigger shadow inference for a known patient ID
    raw_patient_id = "pat-delhi-77382"
    resp = api_client.post(
        "/api/v1/inference/shadow/trigger",
        json={"patient_id": raw_patient_id},
        headers=headers,
    )
    assert resp.status_code == 200

    # Query shadow logs
    logs_resp = api_client.get("/api/v1/inference/shadow/logs?limit=10", headers=headers)
    assert logs_resp.status_code == 200
    logs = logs_resp.json()
    assert len(logs) > 0

    latest_log = logs[0]
    # Invariant: raw patient ID must NEVER be logged directly
    assert latest_log["pseudonymized_patient_id"] != raw_patient_id
    assert latest_log["pseudonymized_patient_id"].startswith("ANON-PAT-")
    assert latest_log["zero_phi_verified"] is True
    assert len(latest_log["feature_hash"]) == 64  # SHA-256 length


def test_concordance_analytics_tracking(api_client, rmp_token):
    """Test Gate 6: Concordance tracking between shadow predictions and human clinical reviews."""
    headers = {"Authorization": f"Bearer {rmp_token}"}

    # Fetch initial concordance metrics
    resp = api_client.get("/api/v1/inference/shadow/concordance", headers=headers)
    assert resp.status_code == 200
    metrics = resp.json()

    assert "total_shadow_evaluations" in metrics
    assert "concordance_rate_pct" in metrics
    assert "mean_latency_ms" in metrics
    assert metrics["operational_mode"] == ModelOperationalMode.SHADOW_MODE.value


def test_rbac_security_and_patient_isolation(api_client, patient_token, rmp_token):
    """Test Gate 7: Security role enforcement and patient portal isolation."""
    pat_headers = {"Authorization": f"Bearer {patient_token}"}

    # Patient accounts are strictly forbidden from direct model inference
    resp_predict = api_client.post(
        "/api/v1/inference/predict",
        json={},
        headers=pat_headers,
    )
    assert resp_predict.status_code == 403

    # Patient accounts are forbidden from inspecting shadow logs
    resp_logs = api_client.get("/api/v1/inference/shadow/logs", headers=pat_headers)
    assert resp_logs.status_code == 403

    # Clinicians cannot trip circuit breaker (Admin/Safety Officer only)
    rmp_headers = {"Authorization": f"Bearer {rmp_token}"}
    resp_breaker = api_client.post(
        "/api/v1/inference/circuit-breaker/toggle",
        json={"active": True},
        headers=rmp_headers,
    )
    assert resp_breaker.status_code == 403


def test_non_causal_vocabulary_contract_enforced(api_client, rmp_token):
    """Test Gate 8: Inviolable non-causal language contract on model explanations."""
    headers = {"Authorization": f"Bearer {rmp_token}"}

    features = FeatureVectorInput().model_dump()
    resp = api_client.post(
        "/api/v1/inference/predict",
        json={"custom_features": features},
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()

    forbidden_terms = ["cause", "causes", "caused", "causing", "due to", "led to", "leads to", "result of", "because"]
    text_to_check = (
        data["approved_explanation"]
        + " "
        + " ".join(a["observational_interpretation"] for a in data["top_attributions"])
    ).lower()

    for term in forbidden_terms:
        assert f" {term} " not in f" {text_to_check} ", f"Forbidden causal word '{term}' found in model explanation"


def test_sub_50ms_inference_throughput_benchmark(api_client, rmp_token):
    """Test Gate 9: Latency SLA ensures sub-50ms inference across continuous evaluations."""
    headers = {"Authorization": f"Bearer {rmp_token}"}
    features = FeatureVectorInput().model_dump()
    latencies = []

    for _ in range(25):
        resp = api_client.post(
            "/api/v1/inference/predict",
            json={"custom_features": features},
            headers=headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        latencies.append(data["latency_ms"])

    mean_latency = sum(latencies) / len(latencies)
    assert mean_latency < 25.0, f"Mean latency {mean_latency}ms exceeded 25ms SLA benchmark"
    assert max(latencies) < 50.0, f"Max latency {max(latencies)}ms exceeded 50ms statutory bound"


def test_concordance_feedback_synchronization_from_clinical_review(api_client, rmp_token):
    """Test Gate 10: Live concordance linkage between clinical review and shadow logs."""
    headers = {"Authorization": f"Bearer {rmp_token}"}
    test_patient = "pat-test-concordance-01"

    # Step 1: Run shadow inference
    resp = api_client.post(
        "/api/v1/inference/shadow/trigger",
        json={"patient_id": test_patient},
        headers=headers,
    )
    assert resp.status_code == 200

    # Step 2: Record feedback directly on inference service
    updated_entry = inference_gateway_service.record_clinician_feedback(
        tenant_id="tenant-apollo-delhi",
        patient_id=test_patient,
        human_action="ACKNOWLEDGED",
    )
    assert updated_entry is not None
    assert updated_entry.concordance_status in (ConcordanceStatus.CONCORDANT, ConcordanceStatus.PENDING_REVIEW)
