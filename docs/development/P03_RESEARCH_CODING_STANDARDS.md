# MIND-DM: Research Engineering & Coding Standards
## Document ID: `P03_RESEARCH_CODING_STANDARDS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Engineering Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md) | [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md)  
**Companion Documents:** [P03_TESTING_STANDARDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/development/P03_TESTING_STANDARDS.md) | [P03_ENVIRONMENT_SETUP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/development/P03_ENVIRONMENT_SETUP.md)

---

## 1. Principles of Healthcare AI Software Engineering

Developing machine learning software for healthcare requires a standard of engineering that surpasses typical academic scripting. In MIND-DM, our code is written to be **transparent, verifiable, type-safe, and clinically auditable**:

1. **Explicit over Implicit:** Magical behavior, hidden global state, and dynamic monkey-patching are strictly forbidden. Data flows must be explicit and deterministic.
2. **Defensive Clinical Assertions:** Critical clinical bounds (e.g., non-negative insulin dosages, glucose rates of change, unit checks) must be asserted at runtime, raising informative exceptions rather than propagating silent corruption.
3. **No Unaudited Assumptions:** Code comments must document the clinical or physiological rationale for mathematical operations (e.g., explaining why a 10-minute lag is subtracted from interstitial readings).

---

## 2. Formatting, Linting & Type Safety

### 2.1 Code Formatting (Ruff)
- **Line Length:** Maximum 100 characters (enforced via `ruff`).
- **Imports:** Grouped and ordered via `isort` rules:
  1. Standard library imports.
  2. Third-party library imports (PyTorch, NumPy, Polars, Pydantic).
  3. Internal package imports (`mind_dm.*`).
- **Quotes:** Double quotes for strings and docstrings; single quotes discouraged.

### 2.2 Strict Static Typing (Mypy)
- All public functions, methods, parameters, and return types must be fully annotated with Python 3.11+ type hints:
  ```python
  def calculate_glucose_derivatives(
      timestamps: List[datetime],
      glucose_values: np.ndarray
  ) -> Tuple[np.ndarray, np.ndarray]:
      """Compute first and second numerical derivatives of glucose time-series."""
      ...
  ```
- Use `Optional[T]` rather than implicit `None`.
- Avoid untyped `Any` in core data pipelines; prefer strongly typed Pydantic models or NumPy/PyTorch shape annotations.

---

## 3. Documentation Standards (Google Python Style)

Every module, class, and public function must feature a Google-style docstring detailing:
- A clear, single-sentence summary of the function's responsibility.
- **Args:** Name, type, and detailed description of every argument.
- **Returns:** Type and clinical/mathematical description of the return value.
- **Raises:** Explicit exceptions raised and their triggering conditions.
- **Clinical/Mathematical Note:** Contextualizing clinical guidance or physiological bounds where applicable.

---

## 4. Mandatory Clinical Invariants & Anti-Patterns

The following programming patterns are classified as **critical anti-patterns** and will be rejected in code review:

```
[FORBIDDEN CODING ANTI-PATTERNS]
1. Bare Except Clauses:
   try: ... except: pass
   --> REASON: Masks critical data errors, silent NaN propagation, and out-of-memory faults.

2. Global Mutable State:
   Defining global variables that accumulate state across multiple inference calls.
   --> REASON: Destroys thread safety, causes cross-patient state leakage, and breaks reproducibility.

3. Fabricated Metrics or Hardcoded Predictions:
   Returning mocked or synthetic metrics in benchmark execution pipelines.
   --> REASON: Severe research misconduct violating GRAVITAS and REA principles.

4. Unchecked Unit Assumptions:
   Assuming glucose is in mg/dL without checking the record's raw_unit attribute.
   --> REASON: Causes catastrophic 18-fold errors (e.g., treating 10 mmol/L as 10 mg/dL).

5. In-Place Normalization across Splits:
   Fitting a scaler on combined (Train + Test) arrays before splitting.
   --> REASON: Leaks test set mean and variance into training representations.
```

---

## 5. Version Control Commit Standards

Commit messages must follow the **Conventional Commits** specification:
- `feat:` A new feature, pipeline stage, or model architecture.
- `fix:` A bug fix in preprocessing, model training, or evaluation.
- `docs:` Documentation additions or updates.
- `test:` Adding or updating automated tests.
- `refactor:` Code restructuring without changing runtime behavior.
- `chore:` Dependency, CI, or tool configuration maintenance.

*Example:* `feat(track_a): implement multi-scale wavelet filter for PISA compression detection`
