# MIND-DM: Model & Artifact Versioning Standards
## Document ID: `P03_MODEL_VERSIONING.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md)  
**Companion Documents:** [P03_EXPERIMENT_CONFIGURATION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_CONFIGURATION.md) | [P03_REPRODUCIBILITY_PROTOCOL.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_REPRODUCIBILITY_PROTOCOL.md) | [P03_DATASET_PROVENANCE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATASET_PROVENANCE.md) | [P03_EXPERIMENT_TRACKING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_TRACKING.md) | [P03_DATA_SPLITTING_POLICY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATA_SPLITTING_POLICY.md)

---

## 1. Traceable Artifact Versioning Standard

In healthcare machine learning, a model weight file without traceable provenance is unusable and dangerous. Every model artifact stored in MIND-DM must have an unbroken, cryptographic link connecting:
1. The **exact code revision** (`git_commit_hash`).
2. The **exact training dataset fingerprint** (`manifest_sha256`).
3. The **exact declarative configuration** (`config_sha256`).
4. The **post-hoc calibration parameters** (temperature scaling parameter $T$, conformal non-conformity score quantile $\hat{q}$).
5. The **formal Clinical Model Card**.

```
+----------------------------------------------------------------------------------------------------+
|                                    MODEL ARTIFACT PACKAGE LAYOUT                                   |
+----------------------------------------------------------------------------------------------------+
| artifacts/models/<model_id>/                                                                       |
|   |-- weights.pt                      # Serialized PyTorch state_dict or LightGBM model binary     |
|   |-- config.yaml                     # Immutable snapshot of the training ExperimentConfig        |
|   |-- model_card.yaml                 # Structured clinical model card (TRIPOD+AI / DECIDE-AI)     |
|   |-- calibration.json                # Post-hoc temperature scaling & conformal quantile params   |
|   |-- feature_schema.json             # Ordered feature names, data types, and scaling boundaries  |
|   `-- evaluation_report.json          # Complete CEGA error grid, AUPRC, and ECE test outcomes     |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Clinical Model Card Specification

MIND-DM mandates that every registered model artifact be accompanied by a formal Clinical Model Card conforming to **TRIPOD+AI** and **DECIDE-AI** reporting recommendations:

### 2.1 Mandatory Model Card Sections
1. **Model Details:** Model ID, architecture family, framework version, developer identity, and release date.
2. **Clinical Approval Status:**
   - `RESEARCH_PROTOTYPE`: Initial exploratory code (default).
   - `CANDIDATE_BENCHMARK`: Evaluated on cross-validation; awaiting external validation.
   - `CLINICAL_REVIEW_ONLY`: Passed all Gate 09–14 criteria; pending formal multi-disciplinary endocrine review.
   > [!CAUTION]
   > **Prohibition of Premature Approval Claims:** An unvalidated or newly trained model must **never** be labeled as "Clinically Approved" or "Diagnostic Grade".
3. **Intended Clinical Use:** Target disease, intended clinical setting (outpatient vs. ICU), intended user (endocrinologist vs. patient), and explicit **out-of-scope uses** (e.g., automated insulin pump control, diagnostic confirmation).
4. **Cohort & Data Provenance:** Dataset manifests utilized, demographic breakdown, baseline glycemic control, and sensor hardware distribution.
5. **Validation Design & Metrics:** Patient-level split methodology, Clarke Error Grid zones, AUPRC, ECE, and median warning lead times.
6. **Known Clinical Limitations & Edge Cases:** Performance degradation during prolonged dropouts, sensor lag caveats, and behavior under rapid post-exercise glucose swings.
7. **Ethical & Safety Controls:** Task E metacognitive abstention rules and human-in-the-loop review requirements.

The canonical template is provided in [`configs/templates/model_card_template.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/templates/model_card_template.yaml).

---

## 3. Post-Hoc Calibration & Prediction Threshold Governance

Model weights cannot be deployed into the Risk Intelligence Layer without an associated `calibration.json` file. This file records:
- **Temperature Scaling Parameter ($T$):** The temperature scalar learned on the validation partition to minimize ECE:
  $$\hat{p}_i = \sigma(z_i / T)$$
- **Conformal Prediction Quantile ($\hat{q}$):** The empirical $(1-\alpha)(1 + 1/n)$ quantile of non-conformity residuals computed on calibration data to guarantee valid coverage intervals:
  $$\mathcal{C}(X_{n+1}) = [\hat{\mu}(X_{n+1}) - \hat{q}, \;\; \hat{\mu}(X_{n+1}) + \hat{q}]$$
- **Alert Dispatch Thresholds:** Clinically approved probability cutoffs for Green, Amber, and Red alert firing.
