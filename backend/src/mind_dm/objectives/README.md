# MIND-DM Research Objectives

This directory contains the five research objectives of MIND-DM. Each one is a
thin **orchestration layer** over the shared backend modules: it defines the
objective's input/output contract, composes the verified shared engines, and adds
its own tests. The heavy lifting (medication semantics, missingness engines, model
evaluation, warning thresholds) stays in the shared packages so there is exactly
one implementation of each rule.

## Objective Structure

| ID | Directory | Research Question |
|----|-----------|-------------------|
| O1 | `objective_01_medication_monitoring/` | What medication evidence exists for this patient, and how strong is it? |
| O2 | `objective_02_data_quality/` | Can this observation series support analysis, and what is wrong with it? |
| O3 | `objective_03_medication_response/` | How did the metric move around a recorded medication change? |
| O4 | `objective_04_risk_prediction/` | Is the record sufficient to score, and which calibrated tier applies? |
| O5 | `objective_05_digital_decision_support/` | How is the estimate presented for clinician review without implying autonomy? |

## Layout of every objective

```
objective_XX_name/
├── README.md      # What it does, inputs, processing, outputs, shared modules, tests
├── schemas/       # Pydantic contracts for the objective's output
├── services/      # Orchestration that composes shared modules
└── tests/         # Objective-level unit tests
```

There are no empty placeholder packages: a subpackage exists only when it contains
real code.

## Design Principles

1. **Separation of concerns.** Each objective owns its contract and orchestration;
   shared engines own the algorithms.

2. **No duplicated implementation.** Common functionality lives in `mind_dm/`
   sibling modules:
   - `clinical/` — clinical data structures and review workflow
   - `medications/` — canonical medication ledger and 5-tier evidence hierarchy
   - `data_engineering/` — missingness, gap detection, temporal handling, quality
   - `feature_engineering/` — reusable feature generation
   - `models/`, `training/`, `optimization/` — model lifecycle
   - `evaluation/` — calibration, abstention, explainability gates, robustness
   - `inference/`, `risk_engine/` — serving and risk calculation
   - `mlops/`, `registry/` — model lifecycle and service registry

3. **Objectives never import each other.** Data crosses objectives as plain
   arguments passed by the calling service or API layer. This prevents circular
   imports and keeps each objective independently testable.

4. **Test isolation.** Each objective has unit tests under its own `tests/`
   directory. Integration tests for the shared engines remain in `backend/tests/`
   organised by shared module.

## Data Flow

```
Raw observations ──► O2 (quality assessment) ─┐
                                              ├─► O3 (before/after response)
Medication ledger ─► O1 (evidence snapshot) ──┘
                                              └─► O4 (sufficiency + tier) ─► O5 (decision card)
```

Arrows are **caller-side wiring**, not imports. A service or API handler passes
each objective's output into the next as arguments.

## Adding New Code

1. Put the implementation in `services/` and its contract in `schemas/`.
2. If the logic is reusable outside the objective, add it to the relevant shared
   module instead and call it from here.
3. Add unit tests in `tests/`.
4. Update the objective `README.md` if the interface changes.
