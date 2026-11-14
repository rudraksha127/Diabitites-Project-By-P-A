"""Comprehensive tests for MIND-DM Dataset Exploration & Research Cohort API.

Validates 100% complete dataset coverage:
  - Catalog and global counts (76,630 patients, 409,576 records)
  - All 10 benchmark result manifests
  - Summary distributions (demographics, HbA1c, TIR, readmissions, medications)
  - Pagination, search, and filtering across all datasets
  - Patient detail profiles and downsampled CGM time-series
  - Inpatient admissions and medication tracking
"""

from fastapi.testclient import TestClient
import pytest

from mind_dm.api.app import app
from mind_dm.security.models import UserRole
from mind_dm.security.tokens import TokenService


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def auth_headers() -> dict[str, str]:
    token = TokenService.create_access_token(
        user_id="usr-test-researcher",
        email="researcher@apollo.in",
        tenant_id="tenant-apollo-mumbai",
        roles=[UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_RESEARCH_STEWARD],
    )
    return {"Authorization": f"Bearer {token}"}


def test_list_datasets(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate dataset catalog contains all 4 canonical cohorts."""
    res = client.get("/api/v1/datasets", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 4
    ids = [d["id"] for d in data]
    assert "SHANGHAI_T2DM" in ids
    assert "SHANGHAI_T1DM" in ids
    assert "UCI_130_HOSPITALS" in ids
    assert "SYNTH_INDIA_T2D" in ids


def test_global_dataset_stats(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate system-wide aggregate stats covering 100% of the ingested data."""
    res = client.get("/api/v1/datasets/stats/global", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_datasets"] == 4
    assert data["total_patients"] == 76630
    assert data["total_records"] == 409576
    assert data["total_cgm_telemetry_points"] == 127982
    assert data["total_hospital_encounters"] == 101766
    assert data["benchmarks_count"] == 10


def test_list_all_benchmarks(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate all 10 benchmark result manifests are accessible."""
    res = client.get("/api/v1/datasets/benchmarks/all", headers=auth_headers)
    assert res.status_code == 200
    benchmarks = res.json()
    assert len(benchmarks) == 10
    ids = [b["benchmark_id"] for b in benchmarks]
    assert "V2-P26" in ids
    assert "V2-P27" in ids
    assert "V2-P30" in ids
    assert "V2-P34" in ids
    assert "V2-P35" in ids


def test_dataset_summary_shanghai_t2dm(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate aggregate summary for Shanghai T2DM CGM cohort."""
    res = client.get("/api/v1/datasets/SHANGHAI_T2DM/summary", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["dataset_id"] == "SHANGHAI_T2DM"
    assert data["patient_count"] == 100
    assert data["record_count"] == 112287
    assert "tir_pct" in data["glycemic_metrics"]
    assert "mean_glucose_mg_dl" in data["glycemic_metrics"]
    assert data["glycemic_metrics"]["tir_pct"] > 70.0


def test_dataset_summary_uci_130(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate aggregate summary for UCI 130 Hospitals dataset."""
    res = client.get("/api/v1/datasets/UCI_130_HOSPITALS/summary", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["dataset_id"] == "UCI_130_HOSPITALS"
    assert data["patient_count"] == 71518
    assert data["record_count"] == 101766
    assert data["clinical_outcomes"]["readmission_30d_percentage"] > 10.0
    assert len(data["medication_metrics"]["top_medications"]) > 0


def test_dataset_summary_synth_india(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate aggregate summary for Synth India T2D outpatient cohort."""
    res = client.get("/api/v1/datasets/SYNTH_INDIA_T2D/summary", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["dataset_id"] == "SYNTH_INDIA_T2D"
    assert data["patient_count"] == 5000
    assert data["record_count"] == 59774
    assert data["glycemic_metrics"]["mean_hba1c"] > 8.0
    assert "optimal_adherence_pct" in data["medication_metrics"]


def test_paginated_patients_shanghai(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate pagination and search on Shanghai T2DM patients."""
    res = client.get("/api/v1/datasets/SHANGHAI_T2DM/patients?page=1&page_size=10", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_patients"] == 100
    assert len(data["patients"]) == 10
    assert data["page"] == 1
    assert data["total_pages"] == 10

    # Search for specific patient
    search_res = client.get("/api/v1/datasets/SHANGHAI_T2DM/patients?search=2000", headers=auth_headers)
    assert search_res.status_code == 200
    search_data = search_res.json()
    assert search_data["total_patients"] >= 1
    assert any("2000" in p["patient_id"] for p in search_data["patients"])


def test_paginated_patients_uci(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate pagination and 30-day readmission filtering on UCI 130 patients."""
    res = client.get("/api/v1/datasets/UCI_130_HOSPITALS/patients?page=1&page_size=15", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_patients"] == 71518
    assert len(data["patients"]) == 15

    # Filter by 30-day readmission risk
    res_risk = client.get("/api/v1/datasets/UCI_130_HOSPITALS/patients?filter_risk=READMITTED_30D&page=1&page_size=10", headers=auth_headers)
    assert res_risk.status_code == 200
    risk_data = res_risk.json()
    assert risk_data["total_patients"] > 5000
    assert all("YES" in p["primary_metric"] for p in risk_data["patients"])


def test_patient_detail_and_cgm_series(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate patient detail profile and downsampled CGM telemetry."""
    pat_id = "MIND-PAT-SHA-2000"
    detail_res = client.get(f"/api/v1/datasets/SHANGHAI_T2DM/patients/{pat_id}", headers=auth_headers)
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["patient_id"] == pat_id
    assert detail["metrics"]["mean_glucose_mg_dl"] > 0

    # Fetch raw CGM stream
    raw_res = client.get(f"/api/v1/datasets/SHANGHAI_T2DM/patients/{pat_id}/cgm?resolution=raw&limit=50", headers=auth_headers)
    assert raw_res.status_code == 200
    raw_data = raw_res.json()
    assert len(raw_data["series"]) == 50
    assert raw_data["resolution"] == "raw"

    # Fetch downsampled 1-hour CGM stream
    hourly_res = client.get(f"/api/v1/datasets/SHANGHAI_T2DM/patients/{pat_id}/cgm?resolution=1h&limit=50", headers=auth_headers)
    assert hourly_res.status_code == 200
    hourly_data = hourly_res.json()
    assert len(hourly_data["series"]) > 0
    assert hourly_data["resolution"] == "1h"
    assert hourly_data["series"][0]["glucose_min"] is not None


def test_patient_encounters_and_medications_uci(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate encounters and medications endpoints for UCI patient."""
    pat_id = "MIND-PAT-UCI-3971700"
    enc_res = client.get(f"/api/v1/datasets/UCI_130_HOSPITALS/patients/{pat_id}/encounters", headers=auth_headers)
    assert enc_res.status_code == 200
    encs = enc_res.json()
    assert len(encs) >= 1

    med_res = client.get(f"/api/v1/datasets/UCI_130_HOSPITALS/patients/{pat_id}/medications", headers=auth_headers)
    assert med_res.status_code == 200
    meds = med_res.json()
    assert isinstance(meds, list)


def test_patient_not_found(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Validate 404 response for non-existent patient."""
    res = client.get("/api/v1/datasets/SHANGHAI_T2DM/patients/NON_EXISTENT_PATIENT", headers=auth_headers)
    assert res.status_code == 404
