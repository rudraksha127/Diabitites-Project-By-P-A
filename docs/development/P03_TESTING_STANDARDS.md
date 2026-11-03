# MIND-DM: Software Quality & Testing Standards
## Document ID: `P03_TESTING_STANDARDS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Engineering Specification  
**Foundation References:** [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md)  
**Companion Documents:** [P03_ENVIRONMENT_SETUP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/development/P03_ENVIRONMENT_SETUP.md) | [P03_RESEARCH_CODING_STANDARDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/development/P03_RESEARCH_CODING_STANDARDS.md)

---

## 1. Testing Philosophy & Clinical AI Quality Mandate

In medical software and healthcare AI, algorithmic bugs translate directly into clinical risks. MIND-DM adopts a rigorous testing hierarchy ensuring that every contract, mathematical transformation, reproducibility utility, and model evaluation function is continuously verified against ground truth:

1. **Deterministic Test Executions:** Unit and contract tests must run quickly ($<10\text{ seconds}$ total) on local developer workstations and continuous integration servers without requiring GPU hardware or access to restricted clinical datasets.
2. **Synthetic Mock Ground Truth:** Tests utilize synthetic, mathematically defined test vectors (e.g., sine waves with known derivative, mock CGM frames, synthetic encounter rows) to verify algorithmic correctness without relying on real patient data.
3. **Continuous Integration (CI) Enforcement:** Pull requests are automatically validated via GitHub Actions ([`.github/workflows/ci.yml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/.github/workflows/ci.yml)) testing code quality, strict typing, and test passes across Python 3.11 and 3.12.

---

## 2. Test Suite Architecture

The repository partitions automated tests into three distinct directories under `tests/`:

```
tests/
|-- __init__.py
|-- contracts/             # Data Contract & Schema Validation Tests
|   |-- __init__.py
|   `-- test_contracts.py  # Pydantic boundary checks, out-of-range bounds, immutability
|
|-- unit/                  # Fast Isolated Unit Tests
|   |-- __init__.py
|   |-- test_reproducibility.py     # Random seed repeatabilities & metadata capture
|   |-- test_provenance.py          # SHA-256 manifest generation & integrity checks
|   |-- test_experiment_config.py   # YAML parsing & hierarchical config validation
|   `-- test_tracking.py            # Local experiment tracking & lifecycle persistence
|
`-- integration/           # Multi-Module Pipeline Tests
    |-- __init__.py
    `-- test_pipeline_smoke.py      # End-to-end data flow on synthetic mock data
```

---

## 3. Specialized Testing Categories

### 3.1 Data Contract & Schema Tests (`tests/contracts/`)
- Verify that out-of-bounds glucose values ($G < 20$ or $> 600\text{ mg/dL}$) trigger validation errors.
- Verify that `Prescription` vs. `Documented Adherence` cannot be conflated.
- Verify that `ActionableWarningEvent` instances are frozen and immutable.

### 3.2 Reproducibility Tests (`tests/unit/test_reproducibility.py`)
- Verify that `set_seed(S)` produces identical random and NumPy sequences when called twice with the same seed $S$.
- Verify that environment metadata introspection accurately records Python version, platform, and git commit.

### 3.3 Data Leakage Audit Tests
- Verify that patient-level splitters produce zero patient overlap ($\text{Train} \cap \text{Val} \cap \text{Test} = \emptyset$).
- Verify that temporal features at index time $t_0$ do not access future timestamps ($t > t_0$).

### 3.4 Provenance & Integrity Tests (`tests/unit/test_provenance.py`)
- Verify that file tampering (modifying a single byte of a data file) causes `verify_manifest_integrity` to return `False` with an explicit hash mismatch record.

---

## 4. Quality Tooling Configurations

The test harness is governed by tool configurations formalized in [`pyproject.toml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/pyproject.toml):
- **Pytest:** `python -m pytest tests -v`
- **Ruff:** `ruff check .` and `ruff format --check .` (line-length: 100)
- **Mypy:** `mypy src/mind_dm` (strict type checking; untyped definitions disallowed)
