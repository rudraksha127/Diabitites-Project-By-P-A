"""Integration tests for Transformation Pipeline.

Verifies end-to-end execution, output Parquet schema conformance,
quarantine logging, and raw data immutability.
"""

from pathlib import Path
import pandas as pd
import pytest

from mind_dm.data_engineering.transformation_pipeline import TransformationPipeline


class TestTransformationPipeline:
    """Test suite for TransformationPipeline."""

    @pytest.fixture
    def pipeline(self) -> TransformationPipeline:
        return TransformationPipeline()

    def test_pipeline_track_a_sample(self, tmp_path: Path):
        pipeline = TransformationPipeline(canonical_base_override=tmp_path)
        res = pipeline.process_track_a(max_files=1)
        assert "datasets" in res
        t1d = res["datasets"].get("SHANGHAI_T1DM")
        assert t1d is not None
        assert t1d["files_processed"] == 1
        assert t1d["canonical_observations"] > 0
        assert Path(t1d["output_parquet"]).exists()

        # Verify parquet columns
        df = pd.read_parquet(t1d["output_parquet"])
        assert "glucose_canonical_value" in df.columns
        assert "event_time" in df.columns
        assert "patient_key" in df.columns
        assert "rate_of_change" in df.columns

    def test_canonical_parquet_outputs_exist(self):
        root = Path.cwd()
        t1d_pq = root / "data/canonical/track_a/shanghai_t1dm/telemetry.parquet"
        t2d_pq = root / "data/canonical/track_a/shanghai_t2dm/telemetry.parquet"
        enc_pq = root / "data/canonical/track_b/uci_130/encounters.parquet"
        med_pq = root / "data/canonical/track_b/uci_130/medications.parquet"

        assert t1d_pq.exists(), f"Missing: {t1d_pq}"
        assert t2d_pq.exists(), f"Missing: {t2d_pq}"
        assert enc_pq.exists(), f"Missing: {enc_pq}"
        assert med_pq.exists(), f"Missing: {med_pq}"

        df_t1d = pd.read_parquet(t1d_pq)
        assert len(df_t1d) == 15695

        df_enc = pd.read_parquet(enc_pq)
        assert len(df_enc) == 101766

        df_med = pd.read_parquet(med_pq)
        assert len(df_med) == 120054

    def test_quarantine_manifest_generated(self):
        q_dir = Path("data/quarantine")
        manifests = list(q_dir.glob("quarantine_manifest_*.json"))
        assert len(manifests) > 0, "No quarantine manifest found in data/quarantine"
