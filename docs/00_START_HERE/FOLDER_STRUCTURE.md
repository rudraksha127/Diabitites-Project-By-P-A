# Folder Structure Guide

## Repository Root

```
Diabities-Project-By-P-A/
├── frontend/                    # React application (Vercel deployment root)
│   ├── public/                  # Static assets
│   ├── src/                     # Application source code
│   │   ├── app/                 # App shell, routing, providers
│   │   ├── components/          # Shared UI components
│   │   ├── features/            # Feature-based modules
│   │   ├── services/            # API clients, inference, patient data
│   │   ├── hooks/               # Custom React hooks
│   │   ├── context/             # React context providers
│   │   ├── types/               # TypeScript types
│   │   ├── utils/               # Utility functions
│   │   ├── constants/           # Application constants
│   │   ├── styles/              # Global styles, tokens
│   │   └── assets/              # Images, icons
│   ├── tests/                   # Unit tests
│   ├── e2e/                     # Playwright E2E tests
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── vercel.json
│
├── backend/                       # Python FastAPI service (Render deployment root)
│   ├── src/
│   │   └── mind_dm/               # Canonical Python package
│   │       ├── api/               # FastAPI routes, middleware
│   │       ├── core/              # Settings, logging, security models
│   │       ├── clinical/          # Clinical consultation service
│   │       ├── security/          # JWT auth, RBAC, PHI sanitizer
│   │       ├── client/            # External service clients
│   │       ├── data/              # Data access, ingestion, normalization
│   │       ├── data_engineering/  # Preprocessing, quality, temporal
│   │       ├── data_platform/     # Database, migrations
│   │       ├── interop/           # ABDM, FHIR integration
│   │       ├── medications/       # Medication reference services
│   │       ├── feature_engineering/ # Reusable feature generation
│   │       ├── models/            # Shared model architectures
│   │       ├── training/          # Training infrastructure
│   │       ├── optimization/      # Hyperparameter optimization
│   │       ├── evaluation/        # Evaluation metrics, calibration
│   │       ├── explainability/    # SHAP, attribution
│   │       ├── inference/         # Inference gateway, shadow mode
│   │       ├── risk_engine/       # Risk calculation services
│   │       ├── patient_portal/    # Patient-facing backend services
│   │       ├── registry/          # Model/service registry
│   │       ├── mlops/             # Model lifecycle
│   │       ├── labeling/          # Data labeling
│   │       ├── experiments/       # Experiment infrastructure
│   │       ├── track_a_cgm/       # Track A (CGM) specific logic
│   │       ├── track_b_t2d/       # Track B (T2D) specific logic
│   │       ├── utils/             # Shared utilities
│   │       └── objectives/        # FIVE MAIN RESEARCH OBJECTIVES
│   │           ├── objective_01_medication_monitoring/ # schemas/ + services/ + tests/
│   │           ├── objective_02_data_quality/ # schemas/ + services/ + tests/
│   │           ├── objective_03_medication_response/ # schemas/ + services/ + tests/
│   │           ├── objective_04_risk_prediction/ # schemas/ + services/ + tests/
│   │           └── objective_05_digital_decision_support/ # schemas/ + services/ + tests/
│   ├── configs/                   # Backend runtime configs
│   ├── schemas/                   # Backend runtime schemas
│   ├── scripts/ops/               # Migration, backup, maintenance
│   ├── tests/                     # Backend test suite
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── Procfile
│   └── pyproject.toml
│
├── docs/                          # NUMBERED DOCUMENTATION (00-09)
│   ├── 00_START_HERE/             # Entry point for newcomers
│   ├── 01_RESEARCH_OBJECTIVES/    # Objective specifications
│   ├── 02_SYSTEM_ARCHITECTURE/    # Architecture decision records
│   ├── 03_DATASETS/               # Dataset documentation
│   ├── 04_AI_MODELS/              # Model documentation
│   ├── 05_FRONTEND/               # Frontend specifications
│   ├── 06_API/                    # API documentation
│   ├── 07_VALIDATION_AND_RESULTS/ # Evaluation, validation
│   ├── 08_REPORTS/                # Organized reports
│   │   ├── COMPLETION_REPORTS/
│   │   ├── RESEARCH_REPORTS/
│   │   ├── AUDIT_REPORTS/
│   │   └── DEPLOYMENT_REPORTS/
│   └── 09_DEPLOYMENT/             # Deployment guides
│
├── data/                          # RESEARCH DATA STORAGE
│   ├── raw/                       # Original datasets (immutable)
│   ├── interim/                   # Intermediate processing outputs
│   ├── processed/                 # Cleaned, normalized data
│   ├── model_ready/               # Train/val/test splits for modeling
│   ├── external/                  # Reference data, terminologies
│   ├── synthetic/                 # Synthetic data for testing
│   ├── manifests/                 # Dataset manifests, checksums
│   └── README.md
│
├── research/                      # RESEARCH AND SCIENTIFIC WORK
│   ├── literature-review/         # Papers, summaries, references
│   ├── experiments/               # Per-objective experiment tracking
│   ├── notebooks/                 # Jupyter notebooks
│   ├── ablation-studies/          # Ablation study results
│   ├── research-papers/           # Draft and published papers
│   ├── protocols/                 # Study protocols
│   └── legacy/                    # Historical code
│
├── configs/                       # RESEARCH CONFIGURATIONS
│   ├── datasets/                  # Dataset configs
│   ├── shared/                    # Shared configs
│   └── objectives/                # Per-objective configs
│
├── artifacts/                     # RESEARCH OUTPUTS
│   ├── models/                    # Trained model checkpoints
│   ├── checkpoints/               # Training checkpoints
│   ├── metrics/                   # Evaluation metrics
│   ├── figures/                   # Generated figures
│   ├── plots/                     # Diagnostic plots
│   └── evaluation/                # Evaluation outputs
│
├── scripts/                       # RESEARCH AUTOMATION
│   ├── data/                      # Data processing scripts
│   ├── preprocessing/             # Preprocessing pipelines
│   ├── training/                  # Training scripts
│   ├── evaluation/                # Evaluation scripts
│   ├── analysis/                  # Analysis scripts
│   └── README.md
│
├── tests/                         # CROSS-PROJECT TESTS
│   ├── integration/               # Frontend-backend integration
│   ├── contract/                  # Schema/contract tests
│   ├── end_to_end/                # Full workflow tests
│   └── README.md
│
├── deployment/                    # DEPLOYMENT SUPPORT
│   ├── docker/                    # Docker Compose, multi-service
│   ├── monitoring/                # Prometheus, Grafana configs
│   ├── scripts/                   # Deploy, rollback scripts
│   ├── local-development/         # Local dev environment
│   └── README.md
│
├── assets/                        # SHARED PROJECT ASSETS
│   ├── diagrams/                  # Architecture, sequence diagrams
│   ├── images/                    # Images for docs, README
│   └── readme/                    # README-specific assets
│
├── .github/
│   └── workflows/                 # CI/CD pipelines
│
├── README.md                      # Main project README
├── CONTRIBUTING.md
├── LICENSE
├── .gitignore
├── .gitattributes
├── .editorconfig
├── .env.example
├── docker-compose.yml
├── pyproject.toml                 # Root (legacy) - DO NOT USE FOR BACKEND
├── src/                           # Root (legacy) duplicate package - preserved, not imported
└── uv.lock
```

## Key Principles

1. **Frontend/Backend Separation**: Each is independently deployable
2. **Research Isolation**: Data, research, configs, artifacts stay out of deployment builds
3. **Objective Modularity**: Five objectives with clear interfaces
4. **Shared Infrastructure**: Common code in `backend/src/mind_dm/` (not duplicated in objectives)
5. **Documentation as Code**: Numbered docs structure mirrors architecture
6. **Legacy Root Package Preserved**: `src/`, `pyproject.toml` and `uv.lock` at the
   repository root are the pre-migration package. Nothing imports them; they are kept
   for history and are excluded from both deployment roots.
