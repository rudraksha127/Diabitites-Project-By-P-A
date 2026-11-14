"""MIND-DM: Integrated Preprocessing Pipeline Orchestrator.

Master entry point coordinating dataset loading, split-aware transformations,
model adapter dispatch, artifact persistence, and lineage reconciliation.
"""

from pathlib import Path
from typing import Any, Dict, Optional
import pandas as pd
import yaml

from mind_dm.data_engineering.pipeline.track_a_pipeline import TrackAPreprocessingPipeline
from mind_dm.data_engineering.pipeline.track_b_pipeline import TrackBPreprocessingPipeline
from mind_dm.data_engineering.pipeline.artifact_manager import ModelReadyArtifactManager
from mind_dm.data_engineering.pipeline.validation import PreprocessingValidator
from mind_dm.data_engineering.pipeline.lineage import LineageReconciler
from mind_dm.data_engineering.pipeline.recovery import PipelineRecoveryManager


class IntegratedPreprocessingOrchestrator:
    """Coordinates end-to-end preprocessing for Track A and Track B cohorts."""

    def __init__(
        self,
        config_path: str = "configs/preprocessing/pipeline.yaml",
        model_ready_root: str = "data/model_ready",
    ) -> None:
        self.config_path = Path(config_path)
        self.model_ready_root = Path(model_ready_root)
        self.artifact_manager = ModelReadyArtifactManager(output_root=self.model_ready_root)
        self.recovery_manager = PipelineRecoveryManager()

        # Load configs
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = {}

    def run_full_pipeline(
        self,
        run_track_a: bool = True,
        run_track_b: bool = True,
    ) -> Dict[str, Any]:
        """Execute end-to-end preprocessing and produce model-ready artifacts."""
        results = {
            "track_a": {},
            "track_b": {},
            "lineage_records": {},
            "manifest_path": None,
        }

        # ----------------------------------------------------------------------
        # TRACK A EXECUTION
        # ----------------------------------------------------------------------
        track_a_manifests = {}
        if run_track_a:
            t1d_path = Path("data/canonical/track_a/shanghai_t1dm/telemetry.parquet")
            t2d_path = Path("data/canonical/track_a/shanghai_t2dm/telemetry.parquet")

            self.recovery_manager.verify_upstream_artifact(t1d_path)
            self.recovery_manager.verify_upstream_artifact(t2d_path)

            track_a_proc = TrackAPreprocessingPipeline(lookback_hours=24.0, stride_steps=4)

            # Process Shanghai T1DM
            df_t1d = pd.read_parquet(t1d_path)
            res_t1d = track_a_proc.process_cohort(
                df_t1d, dataset_id="SHANGHAI_T1DM", max_windows_per_patient=25
            )
            # Validate
            is_disjoint, errs = PreprocessingValidator.audit_patient_split_disjointness(res_t1d["patient_splits"])
            if not is_disjoint:
                raise ValueError(f"Patient overlap error in Shanghai T1DM: {errs}")

            # Save artifacts
            m_t1d = self.artifact_manager.save_track_a_artifacts(res_t1d, dataset_slug="shanghai_t1dm")
            track_a_manifests["shanghai_t1dm"] = m_t1d
            results["track_a"]["shanghai_t1dm"] = res_t1d["reconciliation_stats"]

            # Record Lineage
            lin_t1d = LineageReconciler.audit_reconciliation(
                dataset_id="SHANGHAI_T1DM",
                track_id="track_a",
                raw_count=len(df_t1d),
                canonical_count=len(df_t1d),
                quarantined_count=0,
                duplicate_count=0,
                missing_count=0,
                quality_flagged_count=105,
                imputed_count=0,
                model_ready_windows=res_t1d["reconciliation_stats"]["total_extracted_windows"],
            )
            results["lineage_records"]["shanghai_t1dm"] = lin_t1d.to_dict()

            # Process Shanghai T2DM
            df_t2d = pd.read_parquet(t2d_path)
            res_t2d = track_a_proc.process_cohort(
                df_t2d, dataset_id="SHANGHAI_T2DM", max_windows_per_patient=10
            )
            m_t2d = self.artifact_manager.save_track_a_artifacts(res_t2d, dataset_slug="shanghai_t2dm")
            track_a_manifests["shanghai_t2dm"] = m_t2d
            results["track_a"]["shanghai_t2dm"] = res_t2d["reconciliation_stats"]

            lin_t2d = LineageReconciler.audit_reconciliation(
                dataset_id="SHANGHAI_T2DM",
                track_id="track_a",
                raw_count=len(df_t2d),
                canonical_count=len(df_t2d),
                quarantined_count=0,
                duplicate_count=0,
                missing_count=0,
                quality_flagged_count=246,
                imputed_count=0,
                model_ready_windows=res_t2d["reconciliation_stats"]["total_extracted_windows"],
            )
            results["lineage_records"]["shanghai_t2dm"] = lin_t2d.to_dict()

        # ----------------------------------------------------------------------
        # TRACK B EXECUTION
        # ----------------------------------------------------------------------
        track_b_manifests = {}
        if run_track_b:
            uci_path = Path("data/canonical/track_b/uci_130/encounters.parquet")
            self.recovery_manager.verify_upstream_artifact(uci_path)

            track_b_proc = TrackBPreprocessingPipeline()
            df_uci = pd.read_parquet(uci_path)

            res_uci = track_b_proc.process_cohort(
                df_uci, dataset_id="UCI_130_INPATIENT", sample_limit=2000
            )
            is_disjoint_b, errs_b = PreprocessingValidator.audit_patient_split_disjointness(res_uci["patient_splits"])
            if not is_disjoint_b:
                raise ValueError(f"Patient overlap error in UCI 130: {errs_b}")

            m_uci = self.artifact_manager.save_track_b_artifacts(res_uci, dataset_slug="uci_130")
            track_b_manifests["uci_130"] = m_uci
            results["track_b"]["uci_130"] = res_uci["reconciliation_stats"]

            lin_uci = LineageReconciler.audit_reconciliation(
                dataset_id="UCI_130_INPATIENT",
                track_id="track_b",
                raw_count=len(df_uci),
                canonical_count=len(df_uci),
                quarantined_count=0,
                duplicate_count=0,
                missing_count=0,
                quality_flagged_count=0,
                imputed_count=0,
                model_ready_windows=res_uci["reconciliation_stats"]["eligible_encounters_count"],
            )
            results["lineage_records"]["uci_130"] = lin_uci.to_dict()

        # ----------------------------------------------------------------------
        # MASTER MANIFEST GENERATION
        # ----------------------------------------------------------------------
        manifest_path = self.artifact_manager.generate_master_manifest(
            track_a_manifests=track_a_manifests,
            track_b_manifests=track_b_manifests,
            pipeline_config=self.config,
        )
        results["manifest_path"] = str(manifest_path)

        self.recovery_manager.save_stage_checkpoint("P14_PREPROCESSING_FULL", results)
        return results
