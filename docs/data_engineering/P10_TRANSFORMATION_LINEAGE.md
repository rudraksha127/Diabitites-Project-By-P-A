# P10: End-to-End Transformation Lineage & Provenance Graph

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Research Software Engineer & MLOps Provenance Specialist  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Scientific integrity and regulatory reproducibility demand that every canonical data point can be traced back to its immutable raw source file, row index, and code commit. This document articulates the end-to-end transformation lineage graph implemented in [`transformation_pipeline.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/transformation_pipeline.py), documenting all pipeline transformations from `data/raw/` to `data/canonical/`.

---

## 2. End-to-End Pipeline Lineage Graph

```mermaid
flowchart TD
    subgraph Layer 1: Immutable Raw Sources
        RawT1D["Track A: Shanghai T1DM Excel (19 files)"]
        RawT2D["Track A: Shanghai T2DM Excel (109 files)"]
        RawUCI["Track B: UCI 130 Hospital CSV (101,766 rows)"]
    end

    subgraph Layer 2: Ingestion & Verification
        CheckReadonly[Read-Only File Handles]
        RawT1D --> CheckReadonly
        RawT2D --> CheckReadonly
        RawUCI --> CheckReadonly
        
        SHA256Calc[SHA-256 Checksum Audit]
        CheckReadonly --> SHA256Calc
    end

    subgraph Layer 3: Canonical Transformations
        TSNorm[Timestamp Normalization: Asia/Shanghai & America/New_York]
        UnitHarm[Unit Harmonization: UCUM mg/dL, NGSP %, μmol/L]
        MissNorm[Missing-Code Normalization: 10-Tier Typology]
        ConsistVal[Biomedical Consistency & ROC Validation]
        DupeAudit[Multi-Level Duplicate Detection & Deduplication]
        
        SHA256Calc --> TSNorm --> UnitHarm --> MissNorm --> ConsistVal --> DupeAudit
    end

    subgraph Layer 4: Segregation & Routing
        DupeAudit --> ValidEvents{Valid vs Ineligible}
        ValidEvents -->|Conformant Records| CanonStore[Canonical Parquet Storage]
        ValidEvents -->|Mortality / Physical Bounds Violations| QuarantineStore[Quarantine Registry]
    end

    subgraph Layer 5: Output Artifacts
        CanonStore --> ParquetT1D["data/canonical/track_a/shanghai_t1dm/telemetry.parquet"]
        CanonStore --> ParquetT2D["data/canonical/track_a/shanghai_t2dm/telemetry.parquet"]
        CanonStore --> ParquetUCIEnc["data/canonical/track_b/uci_130/encounters.parquet"]
        CanonStore --> ParquetUCIMed["data/canonical/track_b/uci_130/medications.parquet"]
        
        QuarantineStore --> QuaranManifest["data/quarantine/quarantine_manifest_RUN_ID.json"]
        DupeAudit --> RunManifest["data/manifests/transformation_manifest_RUN_ID.json"]
    end
```

---

## 3. Provenance Linking Structure

Each row in every canonical Parquet store contains a `provenance_reference` foreign key pointing to an immutable [`ProvenanceRecord`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/canonical_schemas.py#L380-L402):

```python
{
    "provenance_id": "PROV-SHA-1001-000120",
    "target_entity_type": "CGMObservationRecord",
    "target_entity_id": "EVT-SHA-1001-000120",
    "source_dataset_id": "SHANGHAI_T1DM",
    "source_file_path": "data/raw/track_a/shanghai/extracted/.../1001_0_20210730.xlsx",
    "source_row_index": 120,
    "source_column_name": "CGM (mg / dl)",
    "source_raw_value": "113.4",
    "source_raw_unit": "mg / dl",
    "mapping_rule_version": "1.0.0",
    "transformation_description": "Identity unit mapping, timestamp minute precision in Asia/Shanghai, ROC calculation",
    "transformation_timestamp": "2026-11-03T16:22:41.498396+00:00",
    "validation_status": "CRYPTOGRAPHICALLY_VERIFIED"
}
```

---

## 4. Run Manifest Specification

Every pipeline execution logs an immutable run manifest in `data/manifests/transformation_manifest_{RUN_ID}.json`. The run manifest captures:
- Master `run_id` and ISO 8601 execution timestamps.
- Raw observation counts ingested per dataset.
- Canonical observation counts generated.
- Quarantined record tallies categorized by failure code.
- Clinical extreme counts preserved.
- Relative paths and storage metrics for all output Parquet datasets.
