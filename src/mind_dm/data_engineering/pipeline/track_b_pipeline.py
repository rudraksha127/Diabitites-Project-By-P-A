"""MIND-DM: Track B (Inpatient EHR) Integrated Preprocessing Pipeline.

Executes end-to-end preprocessing for acute inpatient hospitalization cohorts
with strict patient-grouped split isolation and tabular/event model adapters.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.data_engineering.normalization.fitted_transformers import TrackBFittedTransformers
from mind_dm.data_engineering.adapters.tabular_ml import TabularMLAdapter
from mind_dm.data_engineering.adapters.event_based import EventBasedModelAdapter
from mind_dm.data_engineering.signal_quality.quality_assessment import SignalQualityAssessor


class TrackBPreprocessingPipeline:
    """Orchestrates preprocessing for episodic inpatient hospitalization records."""

    def __init__(self) -> None:
        self.quality_assessor = SignalQualityAssessor()

    def partition_patients_grouped(
        self,
        df_encounters: pd.DataFrame,
        patient_col: str = "patient_key",
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        random_seed: int = 42,
    ) -> Dict[str, List[str]]:
        """Assign all admissions for a given patient exclusively to one partition."""
        unique_pats = sorted(df_encounters[patient_col].unique().tolist())
        rng = np.random.RandomState(random_seed)
        shuffled = unique_pats.copy()
        rng.shuffle(shuffled)

        n = len(shuffled)
        n_train = max(1, int(round(n * train_ratio)))
        n_val = max(1, int(round(n * val_ratio))) if n >= 3 else 0
        n_test = max(1, n - n_train - n_val) if n >= 3 else 0

        train_pats = shuffled[:n_train]
        val_pats = shuffled[n_train : n_train + n_val]
        test_pats = shuffled[n_train + n_val :]

        return {
            "train": train_pats,
            "validation": val_pats,
            "test": test_pats,
        }

    def process_cohort(
        self,
        df_encounters: pd.DataFrame,
        dataset_id: str = "UCI_130_INPATIENT",
        patient_col: str = "patient_key",
        numeric_cols: Optional[List[str]] = None,
        categorical_cols: Optional[List[str]] = None,
        sample_limit: Optional[int] = 2000,
    ) -> Dict[str, Any]:
        """Execute split-aware preprocessing on inpatient encounter records."""
        df_work = df_encounters.head(sample_limit).copy() if sample_limit else df_encounters.copy()

        # Resolve patient column
        if patient_col not in df_work.columns:
            for candidate_pat in ["patient_key", "patient_nbr", "patient_id"]:
                if candidate_pat in df_work.columns:
                    patient_col = candidate_pat
                    break

        # Resolve length of stay column
        if "length_of_stay_days" in df_work.columns:
            los_col = "length_of_stay_days"
        elif "time_in_hospital_days" in df_work.columns:
            los_col = "time_in_hospital_days"
        elif "time_in_hospital" in df_work.columns:
            los_col = "time_in_hospital"
        else:
            los_col = None

        if numeric_cols is None:
            candidate_numerics = [
                "length_of_stay_days",
                "time_in_hospital_days",
                "time_in_hospital",
                "num_lab_procedures",
                "num_procedures",
                "num_medications",
                "number_diagnoses",
                "number_inpatient",
                "number_emergency",
                "number_outpatient",
            ]
            numeric_cols = [c for c in candidate_numerics if c in df_work.columns]

        if categorical_cols is None:
            candidate_categoricals = [
                "race",
                "gender",
                "age_bracket",
                "age",
                "admission_type_id",
                "discharge_disposition_id",
                "admission_source_id",
                "admission_type",
                "discharge_disposition",
                "diabetes_med",
                "diabetesMed",
                "change",
                "change_in_meds",
                "diabetes_med_prescribed",
                "insulin",
            ]
            categorical_cols = [c for c in candidate_categoricals if c in df_work.columns]

        # 1. Eligibility Filtering
        initial_count = len(df_work)
        # Length of stay filter: [1, 14] days if column present
        if los_col and los_col in df_work.columns:
            df_eligible = df_work[(df_work[los_col] >= 1) & (df_work[los_col] <= 14)].copy()
        else:
            df_eligible = df_work.copy()
        eligible_count = len(df_eligible)

        # 2. Grouped Patient Split
        splits = self.partition_patients_grouped(
            df_eligible, patient_col=patient_col
        )

        # 3. Fit transformers STRICTLY on training partition
        df_train = df_eligible[df_eligible[patient_col].isin(splits["train"])]
        transformers = TrackBFittedTransformers()
        transformers.fit_train_data(
            df_train=df_train,
            numeric_cols=numeric_cols,
            categorical_cols=categorical_cols,
        )

        # 4. Process each partition using frozen transformers
        partitions_data = {}
        for split_name in ["train", "validation", "test"]:
            pats = splits[split_name]
            df_split = df_eligible[df_eligible[patient_col].isin(pats)].reset_index(drop=True)

            X_tab, feat_names = TabularMLAdapter.transform_track_b_tabular(
                df_split,
                numeric_cols=numeric_cols,
                categorical_cols=categorical_cols,
                fitted_scalers=transformers.numeric_scalers,
                fitted_encoders=transformers.categorical_encoders,
            )

            # Quality records
            quality_recs, _ = self.quality_assessor.assess_track_b_inpatient(
                df_split, dataset_id=dataset_id
            )

            partitions_data[split_name] = {
                "encounters_count": len(df_split),
                "patients_count": len(pats),
                "tabular_matrix": X_tab,
                "feature_names": feat_names,
                "quality_records": quality_recs[:5],
            }

        return {
            "dataset_id": dataset_id,
            "track_id": "track_b",
            "patient_splits": splits,
            "fitted_transformers": transformers.to_dict(),
            "partitions": partitions_data,
            "reconciliation_stats": {
                "initial_encounters_count": initial_count,
                "eligible_encounters_count": eligible_count,
                "excluded_encounters_count": initial_count - eligible_count,
                "train_encounters": partitions_data["train"]["encounters_count"],
                "validation_encounters": partitions_data["validation"]["encounters_count"],
                "test_encounters": partitions_data["test"]["encounters_count"],
            },
        }
