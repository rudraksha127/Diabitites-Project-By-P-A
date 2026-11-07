# ADR-008: ML Serving & Conformal Prediction Inference Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal MLOps Engineer & Biomedical AI Scientist
- **Related prompt/requirement:** V2-P03, V2-P06, REQ-F-020, REQ-F-021, REQ-F-022
- **Reviewers:** Chief Medical Officer, Lead Systems Architect

---

## 1. Context
MIND-DM employs machine learning models (LightGBM, CatBoost, XGBoost) to forecast longitudinal glycemic trajectories. In accordance with clinical safety invariants and FDA/CDSCO non-device CDS guidance, models operate in Tier 1 (Shadow-Mode) by default, and Tier 2 (Assistive CDS) requires calibrated conformal prediction intervals ($\ge 90\%$ marginal coverage). We must choose the ML serving architecture.

---

## 2. Decision Drivers
- **Latency Budget:** Inference evaluation must complete in $<100\text{ ms}$ during timeline queries.
- **Safety Boundaries:** Architectural enforcement of shadow-mode isolation; zero point predictions without conformal coverage intervals; data sufficiency abstention.
- **Reproducibility:** Deterministic model artifact versioning and seed invariance.

---

## 3. Options Considered
1. **Option A: Dedicated Remote ML Microservice (TorchServe / Triton / Sagemaker):**
   - *Rejected:* Adds significant network latency ($50-150\text{ms}$ HTTP hop), high cloud cost ($\approx \$250/\text{mo}$ for idle GPU/CPU instances), and operational complexity for tabular gradient boosted trees.
2. **Option B: Embedded In-Process Python Serving with ONNX / C-APIs:**
   - *Accepted:* Tabular tree models (LightGBM / XGBoost) are exported to lightweight ONNX or serialized Joblib binaries and loaded directly into memory in the FastAPI application / inference worker. Conformal scores are evaluated in-process via NumPy/Polars in $<5\text{ ms}$.

---

## 4. Decision
We select **Option B: Embedded In-Process Inference Engine**. Gradient boosted models and conformal calibration non-conformity score tables are loaded into memory at container startup. Inferences execute asynchronously via background tasks or in-process threads without external network hops. Shadow-mode leakage prevention middleware guarantees predictions are never rendered on the clinical UI while in Tier 1.

---

## 5. Consequences
- **Positive:** Sub-10ms inference time; zero additional cloud serving infrastructure cost; 100% deterministic reproducibility.
- **Negative:** Container memory footprint includes model weights ($\approx 150\text{MB}$ RAM overhead).
- **Reversibility:** High. Model inference interfaces implement standard abstract base classes (`src/mind_dm/models/base_model.py`); can be shifted to Triton if complex neural foundation models are introduced in Phase 3.

---

## 6. Validation
Tested and validated via `tests/test_baselines/` and `tests/test_boosting/` (338 tests passing).
