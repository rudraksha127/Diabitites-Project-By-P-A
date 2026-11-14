# How to Use This Repository

## For New Contributors

### 1. Start Here
Read the documents in `docs/00_START_HERE/` in order:
1. `PROJECT_OVERVIEW.md` - What this project does
2. `FOLDER_STRUCTURE.md` - Where everything lives
3. `GLOSSARY.md` - Key terms and abbreviations
4. `DEVELOPMENT_SETUP.md` - Get your environment running

### 2. Understand the Architecture
Review `docs/02_SYSTEM_ARCHITECTURE/`:
- `COMPLETE_SYSTEM_ARCHITECTURE.md` - Full system view
- `DATA_FLOW.md` - How data moves through the system
- `FRONTEND_ARCHITECTURE.md` / `BACKEND_ARCHITECTURE.md` - Component details

### 3. Pick Your Area
- **Frontend work**: `docs/05_FRONTEND/`, `frontend/src/`
- **Backend work**: `docs/02_SYSTEM_ARCHITECTURE/BACKEND_ARCHITECTURE.md`, `backend/src/mind_dm/`
- **Research/ML**: `docs/01_RESEARCH_OBJECTIVES/`, `docs/04_AI_MODELS/`, `backend/src/mind_dm/objectives/`
- **Data engineering**: `docs/03_DATASETS/`, `backend/src/mind_dm/data_engineering/`
- **API**: `docs/06_API/`, `backend/src/mind_dm/api/`

## For Researchers

### Running Experiments
1. Check `configs/experiments/` for experiment configurations
2. Use scripts in `scripts/training/`, `scripts/evaluation/`
3. Notebooks in `research/notebooks/` for exploration
4. Results go to `artifacts/` with metadata in `artifacts/metrics/`

### Adding New Experiments
1. Create config in `configs/experiments/<name>/`
2. Add training script in `scripts/training/`
3. Register in `backend/src/mind_dm/experiments/`
4. Document in `docs/04_AI_MODELS/EXPERIMENT_RESULTS.md`

## For Clinicians/Reviewers

### Understanding Model Outputs
1. Read `docs/01_RESEARCH_OBJECTIVES/OBJECTIVE_05_DIGITAL_DECISION_SUPPORT.md`
2. Review `docs/07_VALIDATION_AND_RESULTS/CLINICAL_VALIDATION.md`
3. See `docs/05_FRONTEND/PATIENT_WORKSPACE.md` for UI walkthrough

## For DevOps/Deployment

### Frontend (Vercel)
- Root: `frontend/`
- Config: `frontend/vercel.json`
- Env: `VITE_API_BASE_URL` (set in Vercel dashboard)
- Build: `npm run build` (outputs to `dist/`)

### Backend (Render)
- Root: `backend/`
- Config: `backend/Procfile`, `backend/Dockerfile`
- Env: `backend/.env.example` → Render environment variables
- Migrations: `backend/scripts/ops/run_migrations.py`
- Health: `GET /health`

### Database Migrations
```bash
cd backend
alembic upgrade head
```

## Common Tasks

### Run Frontend Locally
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

### Run Backend Locally
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev,api]"
uvicorn mind_dm.api.app:app --reload
# Open http://localhost:8000/docs
```

### Run Tests
```bash
# Frontend
cd frontend && npm run test

# Backend
cd backend && pytest

# E2E
cd frontend && npm run test:e2e
```

### Add a New Objective Module
1. Create directory in `backend/src/mind_dm/objectives/objective_XX_name/`
2. Add subdirectories: `ingestion/`, `services/`, `schemas/`, `tests/` + objective-specific
3. Create `__init__.py` files
4. Write `README.md` following the template
5. Register in `backend/src/mind_dm/objectives/__init__.py`
6. Document in `docs/01_RESEARCH_OBJECTIVES/`

## Git Workflow

1. Create feature branch from `main`
2. Make changes with descriptive commits
3. Run tests locally
4. Open PR with clear description
5. CI must pass (frontend-ci, backend-ci, integration-checks)
6. Code review required
7. Squash merge to `main`

## Getting Help

- Check existing issues in GitHub
- Review `docs/00_START_HERE/GLOSSARY.md` for terminology
- Look at `docs/02_SYSTEM_ARCHITECTURE/` for design decisions
- Ask in team Slack or GitHub Discussions