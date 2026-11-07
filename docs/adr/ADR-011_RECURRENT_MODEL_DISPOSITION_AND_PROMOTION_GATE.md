# ADR-011: Recurrent Model Production Promotion Gate and Disposition

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal AI Research Scientist & ML Governance Lead
- **Related prompt/requirement:** V2-P27, D-015, D-017, D-022, ADR-001
- **Reviewers:** Chief Medical Officer, Systems Architect, Lead MLOps Engineer

---

## 1. Context
Recurrent neural network architectures (LSTM, GRU, GRU-D) were developed and benchmarked to evaluate whether sequence models capture temporal trajectories in longitudinal diabetes management better than gradient boosted decision trees (XGBoost, CatBoost, LightGBM) and statistical baselines (AR-4, Ridge, Logistic Regression).

Prompt V2-P27 establishes a mandatory acceptance gate:
> **"No model promoted without incremental value."**

We require a definitive architectural decision on whether recurrent neural networks should be promoted to the production clinical inference path or retained as research reference assets.

---

## 2. Decision Drivers
- **Clinical Incremental Value:** A complex deep learning model must demonstrably beat existing simpler models (minimum $+0.02$ AUROC or $\ge 8\%$ RMSE reduction) to justify production deployment.
- **Inference Latency & Efficiency:** Clinician consultations in Indian outpatient clinics last $< 5$ minutes; UI timeline pre-consultation summary must render in $< 1.5$ seconds with API response $< 250$ ms (REQ-NF-004).
- **Interpretability & Calibration:** Non-device Clinical Decision Support requires well-calibrated probabilities ($\text{Brier} \le 0.12$) and verifiable feature attributions (SHAP).
- **Maintenance Overhead:** Deep neural networks require PyTorch runtime dependencies, GPU acceleration for training, and complex gradient monitoring compared to lightweight boosted tree inference.

---

## 3. Options Considered

| Option | Benefits | Drawbacks / Costs | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Full Deep Promotion (Replace Boosted Trees with GRU-D)** | Modern deep learning narrative; continuous decay modeling. | Fails to achieve incremental clinical value (AUROC 0.706 vs 0.712 for CatBoost; RMSE 17.82 vs 16.92 mg/dL for XGBoost). 15x higher parameter count; 30x higher training compute. | **REJECTED** |
| **Option B: Total Deprecation & Code Deletion** | Eliminates code complexity. | Discards validated PyTorch sequence encoders, causal padding extraction, and GRU-D research foundation needed for continuous CGM research. | **REJECTED** |
| **Option C: Differentiated Disposition (Retain as Research Reference Assets)** | Keeps verified PyTorch sequence models as reference implementations; keeps Calibrated Boosted Trees as the active production serving engine. Strictly respects the incremental value gate. | Requires maintaining two modeling codebases in the repository. | **ACCEPTED** |

---

## 4. Decision
We select **Option C (Differentiated Disposition)**:

1. **Production Serving Engine (Active Path):**
   - **Track A (Continuous CGM Forecasting):** Calibrated XGBoost Regressor (RMSE 16.92 mg/dL, Clarke EGA A+B 99.4%).
   - **Track B (Longitudinal EHR Outpatient & Inpatient):** Calibrated CatBoost Classifier (AUROC 0.712, Brier 0.089).
   - Only boosted decision trees are wired into the active clinical inference API (`src/mind_dm/api/`).
2. **Recurrent Models (Research Reference Assets):**
   - LSTM, GRU, and GRU-D architectures in `src/mind_dm/models/recurrent/`, `src/mind_dm/models/gru/`, and `src/mind_dm/models/lstm/` are classified as **Research Reference Assets**.
   - They remain fully verified by unit and integration tests (54 passing tests) for experimental continuity.
   - They are gated from active clinician-facing endpoints until large-scale prospective clinical cohorts ($N > 25,000$) demonstrate proven incremental clinical value exceeding the $+0.02$ AUROC threshold.

---

## 5. Consequences
- **Positive:**
  - Guarantees sub-millisecond model inference latency ($< 0.2$ ms for boosted trees vs $5.5$ ms for GRU-D).
  - Maximizes clinical discrimination and probability calibration on tabular EHR data.
  - Satisfies the regulatory non-device CDS requirement for straightforward feature explanations and auditability.
  - Preserves verified deep learning research implementations for future high-frequency biosensor tracks.
- **Negative:**
  - PyTorch remains a development dependency in the repository for research pipelines.
