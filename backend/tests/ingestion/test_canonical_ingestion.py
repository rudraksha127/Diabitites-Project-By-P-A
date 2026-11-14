"""MIND-DM: Comprehensive Test Suite for Ingestion & Canonical Event Pipeline.

Verifies:
1. Idempotency & Replay Safety (zero duplicates on re-import).
2. Cryptographic Provenance & SHA-256 Batch Checksums.
3. Decoupled 4-Tier Timestamps Causality (effective <= recorded <= received <= available).
4. Dual Representation Invariant (verbatim raw string + standardized metric float).
5. 5-Tier Medication Semantic Hierarchy (prescriptions never inflated to ingestion).
6. Hard Biological Bounds Checking (zero silent drops, explicit quarantine reason).
7. Qualitative Non-Numeric Assay Quarantine (<0.1, Hemolyzed, QNS).
8. Atomic Batch Rollback (both explicit and on unexpected failure).
9. PII / PHI Redaction in Quarantine Payloads & Logs.
10. CGM & EHR Adapters End-to-End Ingestion.
"""

from datetime import datetime, timezone, timedelta
import math
import pytest
import pandas as pd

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
from mind_dm.data.ingestion.canonical_pipeline import CanonicalEventPipeline
from mind_dm.data.ingestion.pii_scrubber import scrub_payload, scrub_string
from mind_dm.data.ingestion.adapters.cgm_adapter import CGMAdapter
from mind_dm.data.ingestion.adapters.ehr_adapter import EHRAdapter


@pytest.fixture
def pipeline():
    return CanonicalEventPipeline()


@pytest.fixture
def sample_raw_records():
    ts = "2026-11-01T08:00:00+00:00"
    return [
        RawRecord(
            source_system="SHANGHAI_CGM",
            source_file="patient_01_cgm.csv",
            source_row_index=0,
            patient_identifier="MIND-PAT-001",
            raw_payload={
                "type": "OBSERVATION",
                "observation_type": "CGM_GLUCOSE",
                "timestamp": ts,
                "value": 7.5,
                "unit": "mmol/L",
            },
        ),
        RawRecord(
            source_system="INDIAN_OUTPATIENT",
            source_file="clinic_oct2026.csv",
            source_row_index=1,
            patient_identifier="MIND-PAT-001",
            raw_payload={
                "type": "OBSERVATION",
                "observation_type": "LAB_HBA1C",
                "timestamp": ts,
                "value": "7.8",
                "unit": "%",
            },
        ),
        RawRecord(
            source_system="INDIAN_OUTPATIENT",
            source_file="clinic_oct2026.csv",
            source_row_index=2,
            patient_identifier="MIND-PAT-001",
            raw_payload={
                "type": "MEDICATION",
                "medication_name": "Metformin",
                "rxnorm_cui": "6809",
                "medication_tier": "1_PRESCRIPTION",
                "timestamp": ts,
                "dose": "500mg",
                "frequency": "BID",
            },
        ),
    ]


class TestCanonicalIngestionPipeline:

    def test_idempotency_and_replay_safety(self, pipeline, sample_raw_records):
        """Re-importing identical batch must yield 0 new records and 0 duplicate insertions."""
        # First import
        summary1 = pipeline.ingest_batch(sample_raw_records, batch_id="BATCH-001")
        assert summary1.status == "COMMITTED"
        assert summary1.total_records == 3
        assert summary1.canonical_observations_created == 2
        assert summary1.canonical_medications_created == 1
        assert summary1.duplicate_records_skipped == 0
        initial_obs_count = len(pipeline.observations)
        initial_med_count = len(pipeline.medications)

        # Second import of exact same records
        summary2 = pipeline.ingest_batch(sample_raw_records, batch_id="BATCH-002")
        assert summary2.status == "COMMITTED"
        assert summary2.total_records == 3
        assert summary2.canonical_observations_created == 0
        assert summary2.canonical_medications_created == 0
        assert summary2.duplicate_records_skipped == 3

        # Verify state in store did not duplicate
        assert len(pipeline.observations) == initial_obs_count
        assert len(pipeline.medications) == initial_med_count

    def test_cryptographic_provenance_and_checksum(self, pipeline, sample_raw_records):
        """Every batch has SHA-256 checksum and every event has provenance hash."""
        summary = pipeline.ingest_batch(sample_raw_records, batch_id="BATCH-PROV")
        assert len(summary.sha256_checksum) == 64

        for obs in pipeline.observations.values():
            assert obs.provenance_hash is not None
            assert len(obs.provenance_hash) == 64
            assert obs.batch_id == "BATCH-PROV"

    def test_decoupled_four_tier_timestamps(self, pipeline):
        """Verifies decoupled timestamps ordering: effective <= recorded <= received <= available."""
        eff_str = "2026-10-15T09:30:00+00:00"
        rec_str = "2026-10-15T09:45:00+00:00"
        ts = pipeline.build_decoupled_timestamps(event_time_raw=eff_str, recorded_time_raw=rec_str)
        assert ts.validate_temporal_order() is True
        assert ts.effective_time <= ts.recorded_time
        assert ts.recorded_time <= ts.received_time
        assert ts.received_time <= ts.available_time

    def test_dual_representation_invariant(self, pipeline):
        """Raw verbatim value and harmonized canonical value must coexist."""
        record = RawRecord(
            source_system="SHANGHAI_CGM",
            source_file="test.csv",
            source_row_index=10,
            patient_identifier="MIND-PAT-100",
            raw_payload={
                "type": "OBSERVATION",
                "observation_type": "CGM_GLUCOSE",
                "timestamp": "2026-11-01T12:00:00Z",
                "value": "10.0",
                "unit": "mmol/L",
            },
        )
        pipeline.ingest_batch([record], batch_id="BATCH-DUAL")
        obs = next(iter(pipeline.observations.values()))
        assert obs.raw_value == "10.0"
        assert obs.raw_unit == "mmol/L"
        # 10.0 mmol/L -> 180.18 mg/dL
        assert math.isclose(obs.canonical_value, 180.18, abs_tol=0.1)
        assert obs.canonical_unit == "mg/dL"
        assert obs.loinc_code == "2339-0"

    def test_five_tier_medication_semantics(self, pipeline):
        """Outpatient prescription must be strictly Tier 1 (Prescription)."""
        record = RawRecord(
            source_system="INDIAN_OUTPATIENT",
            source_file="prescriptions.csv",
            source_row_index=1,
            patient_identifier="MIND-PAT-200",
            raw_payload={
                "type": "MEDICATION",
                "medication_name": "Glimepiride",
                "medication_tier": "1_PRESCRIPTION",
                "rxnorm_cui": "25789",
                "timestamp": "2026-11-01T10:00:00Z",
                "dose": "2mg",
                "dose_unit": "mg",
                "frequency": "QD",
            },
        )
        pipeline.ingest_batch([record], batch_id="BATCH-MED")
        med = next(iter(pipeline.medications.values()))
        assert med.medication_tier == MedicationTier.TIER_1_PRESCRIPTION
        assert med.rxnorm_cui == "25789"
        assert med.canonical_dose == 2.0
        assert med.canonical_dose_unit == "mg"

    def test_biological_bounds_quarantine_routing(self, pipeline):
        """Out-of-bounds values must NOT be dropped silently; routed to quarantine."""
        records = [
            RawRecord(
                source_system="SHANGHAI_CGM",
                source_file="cgm.csv",
                source_row_index=1,
                patient_identifier="PAT-01",
                raw_payload={
                    "type": "OBSERVATION",
                    "observation_type": "CGM_GLUCOSE",
                    "timestamp": "2026-11-01T12:00:00Z",
                    "value": 1800.0,  # Unphysiological extreme (>1500)
                    "unit": "mg/dL",
                },
            ),
            RawRecord(
                source_system="INDIAN_OUTPATIENT",
                source_file="lab.csv",
                source_row_index=2,
                patient_identifier="PAT-01",
                raw_payload={
                    "type": "OBSERVATION",
                    "observation_type": "LAB_HBA1C",
                    "timestamp": "2026-11-01T12:00:00Z",
                    "value": 35.0,  # Impossible HbA1c (>25%)
                    "unit": "%",
                },
            ),
        ]
        summary = pipeline.ingest_batch(records, batch_id="BATCH-BOUNDS")
        assert summary.quarantined_records_count == 2
        assert summary.canonical_observations_created == 0
        assert len(pipeline.quarantine) == 2
        for quar in pipeline.quarantine.values():
            assert quar.reason_code == QuarantineReasonCode.PHYSIOLOGICAL_OUT_OF_BOUNDS

    def test_qualitative_non_numeric_quarantine(self, pipeline):
        """Qualitative assay strings (<0.1, Hemolyzed) must be quarantined with exact reason."""
        records = [
            RawRecord(
                source_system="INDIAN_OUTPATIENT",
                source_file="lab.csv",
                source_row_index=1,
                patient_identifier="PAT-02",
                raw_payload={
                    "type": "OBSERVATION",
                    "observation_type": "LAB_CREATININE",
                    "timestamp": "2026-11-01T12:00:00Z",
                    "value": "Hemolyzed",
                    "unit": "mg/dL",
                },
            ),
            RawRecord(
                source_system="INDIAN_OUTPATIENT",
                source_file="lab.csv",
                source_row_index=2,
                patient_identifier="PAT-02",
                raw_payload={
                    "type": "OBSERVATION",
                    "observation_type": "LAB_CREATININE",
                    "timestamp": "2026-11-01T12:00:00Z",
                    "value": "<0.1",
                    "unit": "mg/dL",
                },
            ),
        ]
        summary = pipeline.ingest_batch(records, batch_id="BATCH-QUAL")
        assert summary.quarantined_records_count == 2
        for quar in pipeline.quarantine.values():
            assert quar.reason_code == QuarantineReasonCode.QUALITATIVE_NON_NUMERIC

    def test_unrecognized_unit_quarantine(self, pipeline):
        """Analyte with unresolvable or incompatible unit is quarantined."""
        record = RawRecord(
            source_system="INDIAN_OUTPATIENT",
            source_file="lab.csv",
            source_row_index=1,
            patient_identifier="PAT-03",
            raw_payload={
                "type": "OBSERVATION",
                "observation_type": "LAB_HBA1C",
                "timestamp": "2026-11-01T12:00:00Z",
                "value": 7.0,
                "unit": "incompatible_unit_xyz",
            },
        )
        summary = pipeline.ingest_batch([record], batch_id="BATCH-UNIT")
        assert summary.quarantined_records_count == 1
        quar = next(iter(pipeline.quarantine.values()))
        assert quar.reason_code == QuarantineReasonCode.UNRECOGNIZED_UNIT

    def test_atomic_batch_rollback_on_failure(self, pipeline, sample_raw_records):
        """Simulated pipeline exception during batch must roll back all staged changes."""
        with pytest.raises(RuntimeError, match="Simulated atomic batch failure"):
            pipeline.ingest_batch(
                sample_raw_records,
                batch_id="BATCH-FAIL",
                simulate_failure_at_index=2,
            )
        # Store must have zero items committed from failed batch
        assert len(pipeline.observations) == 0
        assert len(pipeline.medications) == 0
        assert len(pipeline.quarantine) == 0
        assert pipeline.batch_summaries["BATCH-FAIL"].status == "ROLLED_BACK"

    def test_explicit_batch_rollback(self, pipeline, sample_raw_records):
        """Calling rollback_batch() cleanly purges batch entities."""
        pipeline.ingest_batch(sample_raw_records, batch_id="BATCH-ROLLBACK")
        assert len(pipeline.observations) == 2
        assert len(pipeline.medications) == 1

        success = pipeline.rollback_batch("BATCH-ROLLBACK")
        assert success is True
        assert len(pipeline.observations) == 0
        assert len(pipeline.medications) == 0
        assert pipeline.batch_summaries["BATCH-ROLLBACK"].status == "ROLLED_BACK"

    def test_pii_log_and_quarantine_scrubbing(self, pipeline):
        """Quarantine snippets and log strings must redact Aadhaar, PAN, phone, and patient names."""
        sensitive_payload = {
            "type": "OBSERVATION",
            "observation_type": "LAB_HBA1C",
            "patient_name": "Rajesh Kumar",
            "mobile": "9876543210",
            "aadhaar": "1234 5678 9012",
            "pan": "ABCDE1234F",
            "email": "rajesh@example.com",
            "timestamp": "2026-11-01T10:00:00Z",
            "value": 99.0,  # Out of bounds -> routes to quarantine
            "unit": "%",
        }
        record = RawRecord(
            source_system="CLINIC_A",
            source_file="records.json",
            source_row_index=1,
            patient_identifier="PAT-SENSITIVE",
            raw_payload=sensitive_payload,
        )
        pipeline.ingest_batch([record], batch_id="BATCH-PII")
        quar = next(iter(pipeline.quarantine.values()))
        snippet = quar.scrubbed_raw_data

        # Verify all PII elements were redacted
        assert snippet["patient_name"] == "[REDACTED_PII]"
        assert snippet["mobile"] == "[REDACTED_PII]"
        assert snippet["aadhaar"] == "[REDACTED_PII]"
        assert snippet["pan"] == "[REDACTED_PII]"
        assert snippet["email"] == "[REDACTED_PII]"

        # Test string scrubber directly
        raw_text = "Patient phone is +919876543210 and PAN is ABCDE1234F with Aadhaar 1234 5678 9012"
        scrubbed = scrub_string(raw_text)
        assert "+919876543210" not in scrubbed
        assert "ABCDE1234F" not in scrubbed
        assert "1234 5678 9012" not in scrubbed
        assert "[REDACTED_PHONE]" in scrubbed
        assert "[REDACTED_PAN]" in scrubbed
        assert "[REDACTED_AADHAAR]" in scrubbed

    def test_cgm_adapter_integration(self, pipeline):
        """CGMAdapter must parse DataFrame into valid RawRecord stream."""
        adapter = CGMAdapter(source_system="SHANGHAI_CGM")
        df = pd.DataFrame([
            {"patient_id": "P01", "timestamp": "2026-11-01 08:00:00", "glucose": 6.8, "meal": "breakfast"},
            {"patient_id": "P01", "timestamp": "2026-11-01 08:15:00", "glucose": 7.4, "bolus": 4.0},
        ])
        raw_records = adapter.parse_dataframe(df, source_file="shanghai_p01.csv")
        assert len(raw_records) == 2
        summary = pipeline.ingest_batch(raw_records, batch_id="BATCH-CGM")
        assert summary.canonical_observations_created == 2
        assert summary.quarantined_records_count == 0

    def test_ehr_adapter_integration(self, pipeline):
        """EHRAdapter must expand wide outpatient row into individual observation and medication records."""
        adapter = EHRAdapter(source_system="SYNTH_INDIA_T2D")
        row = {
            "patient_id": "MIND-IND-001",
            "visit_date": "2026-10-10T10:00:00Z",
            "hba1c": 8.1,
            "fpg": 142.0,
            "ppg": 210.0,
            "creatinine": 1.1,
            "systolic_bp": 134,
            "diastolic_bp": 86,
            "medications": "Metformin, Glimepiride",
        }
        records = adapter.parse_outpatient_row(row, source_file="outpatient.csv", row_idx=1)
        # 6 observations (HbA1c, FPG, PPG, Creatinine, SysBP, DiaBP) + 2 meds (Metformin, Glimepiride)
        assert len(records) == 8
        summary = pipeline.ingest_batch(records, batch_id="BATCH-EHR")
        assert summary.canonical_observations_created == 6
        assert summary.canonical_medications_created == 2
        assert summary.quarantined_records_count == 0
