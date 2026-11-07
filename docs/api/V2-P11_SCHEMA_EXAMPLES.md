# MIND-DM — API Schema Examples & Payloads

**Document Identifier:** `V2-P11-EXM-01`  
**Version:** 1.0 (Authoritative JSON Payload Catalog)  
**Standard Compliance:** JSON Schema Draft 2020-12, RFC 7807  
**Privacy Invariant:** Zero Real-World PHI (All synthetic Indian clinical fixtures)  
**Status:** Approved for Implementation  

---

## 1. Longitudinal Patient Timeline Response (`GET /api/v1/patients/{id}/timeline`)

```json
{
  "patient_id": "018f1a23-4b5c-7d8e-9f01-23456789abcd",
  "tenant_id": "018f1a00-1111-7222-8333-999988887777",
  "demographics": {
    "full_name": "Ananya Sen",
    "year_of_birth": 1974,
    "age": 52,
    "biological_sex": "FEMALE",
    "phone_hash_masked": "HMAC-SHA256:e907...8b2a",
    "abha_id": "91-4820-1928-4410",
    "computed_bmi": 28.4
  },
  "glance_summary": {
    "latest_hba1c": {
      "canonical_value": 8.4,
      "canonical_unit": "%",
      "raw_value": "8.4",
      "raw_unit": "%",
      "delta_from_baseline": 0.8,
      "collection_date": "2026-10-12T07:45:00+05:30",
      "status": "ELEVATED"
    },
    "renal_egfr": {
      "canonical_value": 64.0,
      "canonical_unit": "mL/min/1.73m²",
      "ckd_stage": "G2",
      "slope_24m": -1.2,
      "status": "STABLE_MONITOR"
    },
    "blood_pressure": {
      "systolic": 136,
      "diastolic": 84,
      "mean_90d": "134/82 mmHg",
      "status": "TARGET_CONTROL"
    },
    "adherence_180d": {
      "pdc_ratio": 0.68,
      "status": "REFILL_GAP_DETECTED",
      "active_gap_days": 42
    }
  },
  "trajectory_observations": [
    {
      "observation_id": "018f2001-aaaa-bbbb-cccc-111122223333",
      "code": "HBA1C",
      "name": "Glycated Hemoglobin",
      "canonical_value": 7.4,
      "canonical_unit": "%",
      "raw_value": "7.4",
      "raw_unit": "%",
      "source_lab_name": "Dr. Lal PathLabs",
      "effective_time": "2024-11-14T08:00:00+05:30",
      "recorded_time": "2024-11-14T18:30:00+05:30"
    },
    {
      "observation_id": "018f2002-aaaa-bbbb-cccc-111122223333",
      "code": "HBA1C",
      "name": "Glycated Hemoglobin",
      "canonical_value": 7.6,
      "canonical_unit": "%",
      "raw_value": "7.6",
      "raw_unit": "%",
      "source_lab_name": "Metropolis Healthcare",
      "effective_time": "2025-05-18T09:15:00+05:30",
      "recorded_time": "2025-05-18T20:00:00+05:30"
    },
    {
      "observation_id": "018f2003-aaaa-bbbb-cccc-111122223333",
      "code": "HBA1C",
      "name": "Glycated Hemoglobin",
      "canonical_value": 8.4,
      "canonical_unit": "%",
      "raw_value": "8.4",
      "raw_unit": "%",
      "source_lab_name": "Dr. Lal PathLabs",
      "effective_time": "2026-10-12T07:45:00+05:30",
      "recorded_time": "2026-10-12T17:15:00+05:30"
    }
  ],
  "active_medications": [
    {
      "event_id": "018f3001-1111-2222-3333-444455556666",
      "event_tier": "2_DISPENSING",
      "brand_name": "Galvus Met 50/500",
      "generic_concept": "Vildagliptin 50mg + Metformin Hydrochloride 500mg",
      "pharmacological_class": "DPP-4 inhibitor + Biguanide",
      "dosage_instruction": "1 tablet twice daily with meals",
      "days_of_supply": 60,
      "start_date": "2026-08-15",
      "coverage_status": "COVERED"
    },
    {
      "event_id": "018f3002-1111-2222-3333-444455556666",
      "event_tier": "2_DISPENSING",
      "brand_name": "Amaryl 2mg",
      "generic_concept": "Glimepiride 2mg",
      "pharmacological_class": "Sulfonylurea",
      "dosage_instruction": "1 tablet once daily before breakfast",
      "days_of_supply": 30,
      "start_date": "2026-09-01",
      "coverage_status": "EXPIRED_GAP"
    }
  ],
  "statutory_disclaimer": "Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device. Clinician retains 100% therapeutic authority."
}
```

---

## 2. One-Click Provenance Response (`GET /api/v1/observations/{id}/provenance`)

```json
{
  "observation_id": "018f2003-aaaa-bbbb-cccc-111122223333",
  "patient_id": "018f1a23-4b5c-7d8e-9f01-23456789abcd",
  "test_name": "Hemoglobin A1c (HbA1c)",
  "raw_value": "8.4",
  "raw_unit": "%",
  "reference_range": "Normal: 4.0 - 5.6 %, Prediabetes: 5.7 - 6.4 %, Diabetes: >= 6.5 %",
  "diagnostic_center": "Dr. Lal PathLabs Ltd. (National Reference Lab, Rohini, New Delhi)",
  "specimen_collection_time": "2026-10-12T07:45:00+05:30",
  "lab_reported_time": "2026-10-12T17:15:00+05:30",
  "certifying_pathologist": "Dr. R. Verma, MBBS, MD (Pathology)",
  "laboratory_accreditation": "NABL (ISO 15189:2012) / CAP Certified",
  "source_document": {
    "artifact_id": "018f4001-9999-8888-7777-666655554444",
    "file_name": "LabReport_AnanyaSen_12Oct2026.pdf",
    "sha256_checksum": "e9076dd83e578f189b5ec990c47bff613c66875019a8b2a0aa85c0491907a98c",
    "presigned_download_url": "https://mind-dm-vault.s3.ap-south-1.amazonaws.com/tenants/t-01/documents/e9076...pdf?X-Amz-Expires=900"
  }
}
```

---

## 3. Assistive Conformal CDS Risk Evaluation (`POST /api/v1/cds/evaluate`)

```json
{
  "status": "ACTIVE_WARNING",
  "patient_id": "018f1a23-4b5c-7d8e-9f01-23456789abcd",
  "model_metadata": {
    "model_name": "MIND-DM-TrackB-Champion-XGBoost",
    "model_version": "v2.1.0",
    "calibration_method": "Split Conformal Prediction (Non-parametric)"
  },
  "conformal_forecast": {
    "projected_metric": "HbA1c_90D",
    "point_estimate": 8.90,
    "conformal_interval": [8.60, 9.30],
    "guaranteed_marginal_coverage": 0.900,
    "historical_data_sufficiency": "SUFFICIENT (3 HbA1c tests in 24 months)"
  },
  "contributing_risk_factors": [
    {
      "factor": "Medication Refill Gap",
      "detail": "Glimepiride 2mg dispensing gap of 42 days (PDC: 68%)",
      "direction": "INCREASING_RISK"
    },
    {
      "factor": "Baseline Velocity",
      "detail": "Upward glycemic drift of +0.4% HbA1c per quarter over past 12 months",
      "direction": "INCREASING_RISK"
    }
  ],
  "allowable_actions": [
    "ACKNOWLEDGE_REGIMEN_ADJUSTED",
    "ACKNOWLEDGE_COUNSELING_REINFORCED",
    "DISMISS_CLINICAL_DISAGREEMENT"
  ],
  "statutory_disclaimer": "Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device. Clinician retains 100% therapeutic authority."
}
```

---

## 4. Probable Duplicate Detected RFC 7807 Error Response (`409 Conflict`)

```json
{
  "type": "https://mind-dm.org/errors/ERR_PAT_001_DUPLICATE_DETECTED",
  "title": "Patient Duplicate Candidate Identified",
  "status": 409,
  "detail": "A patient with an identical salted phone hash and year of birth (1974) is already active in this clinic organization.",
  "instance": "/api/v1/patients",
  "code": "ERR_PAT_001",
  "correlation_id": "req_8f1a239b_20261107",
  "duplicate_context": {
    "candidate_patient_id": "018f1a00-9999-8888-7777-666655554444",
    "masked_identifier": "P-****1024",
    "registered_year_of_birth": 1974,
    "last_encounter_date": "2026-08-14",
    "matching_algorithm": "DETERMINISTIC_PHONE_HASH_AND_DOB",
    "similarity_score": 1.00
  }
}
```
