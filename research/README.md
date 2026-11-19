# Research & Scientific Investigation Directory

This directory encompasses the experimental research programs, scientific methodologies, notebooks, and clinical validation protocols developed under the **MIND-DM** project.

> [!IMPORTANT]
> **Dedicated Research Objectives Suite:**  
> All 5 core research objectives (O1 to O5), executable experiment scripts, interactive Google Colab/Jupyter notebooks, benchmark reports, and multi-dataset cross-validation results are organized in the dedicated workspace directory:  
> 🔗 **[`../research_objectives_suite/README.md`](../research_objectives_suite/README.md)**  
> 📊 **Multi-Dataset Cross-Validation Matrix:** [`../research_objectives_suite/CROSS_DATASET_BENCHMARK_MATRIX.md`](../research_objectives_suite/CROSS_DATASET_BENCHMARK_MATRIX.md)

---

---

## Master Scientific Documentation Links

For the consolidated, peer-reviewed-level documentation of this research program, refer to the master documentation suite:

1. **Research Strategy & Intended Use:** [`docs/01_RESEARCH_STRATEGY.md`](../docs/01_RESEARCH_STRATEGY.md)
2. **Systematic Literature Review & Prior Art:** [`docs/02_LITERATURE_REVIEW_AND_PRIOR_ART.md`](../docs/02_LITERATURE_REVIEW_AND_PRIOR_ART.md)
3. **Scientific Methodology & Invariant Protocol:** [`docs/03_RESEARCH_METHODOLOGY_PROTOCOL.md`](../docs/03_RESEARCH_METHODOLOGY_PROTOCOL.md)
4. **AI Modeling Architecture (Baselines, Boosting, Temporal):** [`docs/07_AI_MODELING_PROGRAM.md`](../docs/07_AI_MODELING_PROGRAM.md)
5. **Model Evaluation, Calibration & Conformal Uncertainty:** [`docs/08_MODEL_EVALUATION_CALIBRATION_UNCERTAINTY.md`](../docs/08_MODEL_EVALUATION_CALIBRATION_UNCERTAINTY.md)
6. **Publication Paper Manuscript:** [`docs/14_RESEARCH_SYNTHESIS_AND_PAPER.md`](../docs/14_RESEARCH_SYNTHESIS_AND_PAPER.md)

---

## Directory Organization

- `literature-review/`: Systematic literature surveys, peer-reviewed clinical summaries, and academic references.
- `experiments/`: Objective-wise research experiments:
  - `baselines/`: Statistical baselines (LOCF, Linear Trend, AR-4, Regularized Logistic Regression).
  - `boosting/`: Gradient Boosted Decision Tree models (CatBoost, LightGBM, XGBoost).
  - `lstm/` & `gru/`: Recurrent deep learning temporal networks (LSTM, GRU, GRU-D).
  - `optimization/`: Hyperparameter optimization studies (Optuna pruning, search spaces).
  - `objective_01/` to `objective_05/`: Specific research pipelines aligned with Objectives O1 to O5.
- `notebooks/`: Interactive Jupyter exploration, data diagnostics, visual validation, and model interpretation notebooks.
- `ablation-studies/`: Component ablation logs, temporal window variation tests, and feature importance ablations.
- `research-papers/`: Draft manuscripts, abstracts, and publication supplementary material (compiled in `docs/14_RESEARCH_SYNTHESIS_AND_PAPER.md`).
- `protocols/`: Clinical study protocols, ethics board review templates, and validation rubrics.
- `legacy/src/`: Archived baseline and prototype research source files preserved for reproducibility.

---

## Reproducibility
All research experiments can be reproduced using standard configurations found in `configs/objectives/` and automated runner scripts located in `scripts/`.
