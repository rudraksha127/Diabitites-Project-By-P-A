# Research Data Storage & Governance

This directory is the dedicated research storage volume for MIND-DM datasets.

> [!WARNING]
> **STRICT PRIVACY POLICY: ZERO PATIENT DATA IN GIT**
> Under HIPAA, GDPR, and Indian DPDP Act regulations, raw Protected Health Information (PHI) or identifiable clinical datasets must NEVER be checked into source control. All datasets stored here must be de-identified, pseudonymized, or synthetic.

---

## Folder Hierarchy

- `raw/`: Unaltered source datasets (read-only snapshots with acquisition manifests).
- `interim/`: Intermediate transformed states during multi-stage data pipelines.
- `processed/`: Harmonized, schema-validated longitudinal records.
- `model_ready/`: Formatted temporal feature matrices, tensors, and split cohorts (train/validation/test).
- `external/`: Reference ontologies, LOINC/SNOMED-CT crosswalks, WHO ATC hierarchies, and PMBJP drug catalogs.
- `synthetic/`: Generated test cohorts and statistical mock cohorts (e.g. `SYNTH_INDIA_T2D`).
- `manifests/`: Cryptographic checksums (SHA-256), dataset registration cards, and lineage records.

---

## Deployment Isolation
This `data/` directory is strictly excluded from frontend (Vercel) and backend (Render) deployment bundles. Backend runtime access to persistent data is handled via sovereign database connectors (`DATABASE_URL`).
