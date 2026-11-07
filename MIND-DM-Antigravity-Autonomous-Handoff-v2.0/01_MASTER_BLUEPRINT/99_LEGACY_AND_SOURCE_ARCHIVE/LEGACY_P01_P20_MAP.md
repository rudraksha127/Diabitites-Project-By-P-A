# Legacy P01–P20 Preservation and Migration Map

**Status:** Preliminary map reconstructed from conversation context, not file-level verification.

| Legacy prompt | Remembered scope | New destination | Preliminary disposition |
|---|---|---|---|
| P01 | Research scope and objectives | V2-P01, P04, P14 | Retain and reconcile with revised 7-objective proposal |
| P02 | Architecture and repository structure | V2-P00, P09 | Audit/reuse after repo inspection |
| P03 | Reproducibility and development standards | V2-P14, P23, master instruction | Retain and strengthen |
| P04 | Dataset research, verification, licensing and registry | V2-P15 | Retain; refresh suitability/access |
| P05 | Dataset acquisition/download/integrity | V2-P16 | Reuse if lawful and checksummed |
| P06 | Schema inspection and variable mapping | V2-P17 | Reuse with source evidence |
| P07 | EDA and data-quality profiling | V2-P17, P20, P21 | Reuse/re-run on frozen cohort |
| P08 | Cohort selection/dataset freeze | V2-P21 | Reassess using final endpoint |
| P09 | Canonical patient event schema | V2-P10, P18 | Retain/adapt |
| P10 | Timestamp/unit normalization and duplicate handling | V2-P19 | Retain/adapt and expand availability timestamps |
| P11 | Missingness analysis/representation | V2-P20, P26 | Retain; add missingness mechanism caveats |
| P12 | Irregular time-series engineering | V2-P20, P28 | Retain if cohort supports it |
| P13 | Measurement noise/sensor artifact detection | V2-P20, P33 | Separate CGM sensor artifacts from EHR data quality |
| P14 | Integrated preprocessing pipeline | V2-P18–P20 | Retain after leakage/provenance review |
| P15 | Prediction targets/labels | V2-P22, P23 | Reassess; clinician/statistician sign-off |
| P16 | Statistical baselines | V2-P24 | Reproduce and validate |
| P17 | Boosted ML | V2-P25 | Reproduce and compare fairly |
| P18 | Hyperparameter tuning/model selection | V2-P30 | Reuse only with split/leakage evidence |
| P19 | LSTM | V2-P27 | Research asset; conditional on adequate data |
| P20 | GRU | V2-P27 | Research asset; conditional on adequate data |

## Rules for audit and migration

1. P00 must inspect actual repository and all artifacts before assigning final status.
2. Classify each actual artifact as `RETAIN`, `ADAPT`, `REFERENCE_ONLY`, `SUPERSEDED`, or `UNKNOWN`.
3. Record old path, checksum, current path, mapped prompt, rationale, tests/evidence and approval.
4. Keep an immutable original snapshot.
5. Do not delete superseded work until the owner explicitly approves; remove only from the active path after migration.
6. If an old artifact cannot be located, record `NOT_FOUND_IN_AUDITED_WORKSPACE`; do not invent its contents.

This map describes the known topic sequence, not proof that each prompt was executed successfully.
