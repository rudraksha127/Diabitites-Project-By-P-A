"""MIND-DM: Model-Ready Artifact Manager.

Serializes preprocessed tensors, analytical tables, and JSON manifests
with cryptographic SHA-256 checksums to guarantee full scientific reproducibility.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import numpy as np
import pandas as pd


class ModelReadyArtifactManager:
    """Serializes processed model-ready outputs and produces auditable manifests."""

    def __init__(self, output_root: Union[str, Path] = "data/model_ready") -> None:
        self.output_root = Path(output_root)
        self.output_root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def compute_file_sha256(file_path: Union[str, Path]) -> str:
        """Compute SHA-256 checksum of a file."""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        return hasher.hexdigest()

    def save_track_a_artifacts(
        self,
        cohort_results: Dict[str, Any],
        dataset_slug: str = "shanghai_t1dm",
    ) -> Dict[str, Any]:
        """Save Track A tensors and tabular features to disk."""
        cohort_dir = self.output_root / "track_a" / dataset_slug
        cohort_dir.mkdir(parents=True, exist_ok=True)
        manifest_entries = {}

        for split_name, split_data in cohort_results["partitions"].items():
            split_dir = cohort_dir / split_name
            split_dir.mkdir(parents=True, exist_ok=True)

            # 1. Save Tabular features as Parquet
            df_tab = pd.DataFrame(split_data["tabular_features"])
            tab_path = split_dir / "tabular_features.parquet"
            df_tab.to_parquet(tab_path, index=False)

            # 2. Save Tensors as NPZ archive
            npz_path = split_dir / "sequence_tensors.npz"
            lstm_dict = split_data["lstm_batch"]
            grud_dict = split_data["grud_batch"]
            trans_dict = split_data["transformer_batch"]

            np.savez_compressed(
                npz_path,
                lstm_X=lstm_dict["X"],
                lstm_pad_mask=lstm_dict["pad_mask"],
                lstm_seq_mask=lstm_dict["seq_mask"],
                lstm_lengths=lstm_dict["lengths"],
                grud_X=grud_dict["X"],
                grud_M=grud_dict["M"],
                grud_Delta=grud_dict["Delta"],
                grud_S=grud_dict["S"],
                grud_Q=grud_dict["Q"],
                trans_values=trans_dict["values"],
                trans_embeddings=trans_dict["temporal_embeddings"],
                trans_attention_mask=trans_dict["attention_mask"],
            )

            manifest_entries[split_name] = {
                "tabular_parquet": str(tab_path),
                "tabular_sha256": self.compute_file_sha256(tab_path),
                "tabular_rows": len(df_tab),
                "tensors_npz": str(npz_path),
                "tensors_sha256": self.compute_file_sha256(npz_path),
                "sequence_count": split_data["sequences_count"],
            }

        return manifest_entries

    def save_track_b_artifacts(
        self,
        cohort_results: Dict[str, Any],
        dataset_slug: str = "uci_130",
    ) -> Dict[str, Any]:
        """Save Track B matrix and features to disk."""
        cohort_dir = self.output_root / "track_b" / dataset_slug
        cohort_dir.mkdir(parents=True, exist_ok=True)
        manifest_entries = {}

        for split_name, split_data in cohort_results["partitions"].items():
            split_dir = cohort_dir / split_name
            split_dir.mkdir(parents=True, exist_ok=True)

            X_mat = split_data["tabular_matrix"]
            feat_names = split_data["feature_names"]

            df_tab = pd.DataFrame(X_mat, columns=feat_names)
            tab_path = split_dir / "tabular_encounters.parquet"
            df_tab.to_parquet(tab_path, index=False)

            manifest_entries[split_name] = {
                "tabular_parquet": str(tab_path),
                "tabular_sha256": self.compute_file_sha256(tab_path),
                "encounter_count": len(df_tab),
                "feature_count": len(feat_names),
            }

        return manifest_entries

    def generate_master_manifest(
        self,
        track_a_manifests: Dict[str, Any],
        track_b_manifests: Dict[str, Any],
        pipeline_config: Dict[str, Any],
    ) -> Path:
        """Create global reproducible master manifest JSON."""
        manifest = {
            "pipeline_name": "MIND_DM_INTEGRATED_PREPROCESSING",
            "pipeline_version": "1.0.0",
            "generation_timestamp": datetime.now(timezone.utc).isoformat(),
            "pipeline_config": pipeline_config,
            "track_a": track_a_manifests,
            "track_b": track_b_manifests,
        }
        out_path = self.output_root / "preprocessing_manifest.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
        return out_path
