# MIND-DM: Architecture Dependency Map & Module Boundary Matrix
## Document ID: `P02_DEPENDENCY_MAP.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 02 of 54 — System Architecture & Repository Design  
**Document Version:** 1.0.0  
**Status:** Approved Architectural Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md)  
**Companion Documents:** [P02_SYSTEM_ARCHITECTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) | [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P02_ARCHITECTURE_DECISION_RECORDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md)

---

## 1. Inter-Module Dependency Graph

The repository architecture enforces strict unidirectional flow across layers. Circular dependencies, downward imports, and cross-track imports are strictly prohibited:

```mermaid
flowchart TD
    subgraph S1["Core Data & Platform Modules"]
        DP["mind_dm.data_platform"]
        DE["mind_dm.data_engineering"]
        FE["mind_dm.feature_engineering"]
    end

    subgraph S2["Domain Track Modules (Isolated Peers)"]
        TA["mind_dm.track_a_cgm"]
        TB["mind_dm.track_b_t2d"]
    end

    subgraph S3["Model Architectures"]
        MOD["mind_dm.models"]
    end

    subgraph S4["Validation, Intelligence & Explanations"]
        EVAL["mind_dm.evaluation"]
        XAI["mind_dm.explainability"]
        RISK["mind_dm.risk_engine"]
    end

    subgraph S5["Governance & Service Interfaces"]
        MLOPS["mind_dm.mlops"]
        API["mind_dm.api"]
    end

    DP --> DE
    DE --> FE
    
    FE --> TA
    FE --> TB
    
    TA --> MOD
    TB --> MOD
    
    MOD --> EVAL
    MOD --> XAI
    MOD --> RISK
    
    EVAL --> MLOPS
    XAI --> API
    RISK --> API
    MLOPS -.-> MOD

    %% Anti-Pattern Assertions (Forbidden Lines)
    TA x-.-x TB
```

---

## 2. Module Boundary Matrix

The following matrix documents permitted import relationships between internal modules in `src/mind_dm`. An entry of `ALLOWED` indicates that the row module is permitted to import from the column module; an entry of `FORBIDDEN` indicates an architectural violation:

| Ingesting Module (Caller) \ Provider Module | `data_platform` | `data_engineering` | `feature_engineering` | `track_a_cgm` | `track_b_t2d` | `models` | `evaluation` | `explainability` | `risk_engine` | `mlops` | `api` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `mind_dm.data_platform` | — | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.data_engineering` | **ALLOWED** | — | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.feature_engineering` | FORBIDDEN | **ALLOWED** | — | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.track_a_cgm` | FORBIDDEN | **ALLOWED** | **ALLOWED** | — | **FORBIDDEN** | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.track_b_t2d` | FORBIDDEN | **ALLOWED** | **ALLOWED** | **FORBIDDEN** | — | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.models` | FORBIDDEN | FORBIDDEN | **ALLOWED** | **ALLOWED** | **ALLOWED** | — | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.evaluation` | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | **ALLOWED** | — | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.explainability` | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | **ALLOWED** | FORBIDDEN | — | FORBIDDEN | FORBIDDEN | FORBIDDEN |
| `mind_dm.risk_engine` | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | **ALLOWED** | **ALLOWED** | **ALLOWED** | — | FORBIDDEN | FORBIDDEN |
| `mind_dm.mlops` | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | **ALLOWED** | **ALLOWED** | FORBIDDEN | FORBIDDEN | — | FORBIDDEN |
| `mind_dm.api` | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | FORBIDDEN | **ALLOWED** | FORBIDDEN | **ALLOWED** | **ALLOWED** | FORBIDDEN | — |

---

## 3. Strict Boundary Rules & Anti-Patterns

### Rule 1: The Track Segregation Invariant (`track_a_cgm` $\bot$ `track_b_t2d`)
- `mind_dm.track_a_cgm` and `mind_dm.track_b_t2d` are independent domain modules.
- Neither package may import from the other.
- Shared mathematical algorithms (e.g., rolling means, date arithmetic, exponential decay) must reside in `feature_engineering` or `data_engineering`.

### Rule 2: Model Hardware Agnosticism
- Machine learning models in `src/mind_dm/models` accept normalized tensors, numpy arrays, or standardized Pydantic vectors.
- Models do not read files directly from disk, do not parse CSV/Parquet files, and do not reference specific patient IDs.

### Rule 3: Pure Evaluation Isolation
- Metrics and Error Grid implementations in `src/mind_dm/evaluation` must be deterministic mathematical functions accepting predicted arrays ($\hat{y}$) and true arrays ($y$). They must have no side-effects and no dependency on model training state.
