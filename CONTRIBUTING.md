# Contributing to MIND-DM

Thank you for your interest in contributing to the **MIND-DM** (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System) repository.

---

## 1. Monorepo Architecture Overview

This repository is organized as a unified monorepo with strict boundary separation:
- `frontend/`: Independent React/TypeScript application (Vercel deployment root).
- `backend/`: Independent Python/FastAPI service (Render deployment root) containing canonical packages and five research objective service layers.
- `data/`: Isolated research data storage with strict privacy controls.
- `research/`: Research experiments, notebooks, protocols, and legacy implementations.
- `configs/`: Research and experiment configurations.
- `artifacts/`: Research models, metrics, figures, and evaluation reports.
- `scripts/`: Research automation scripts (data, preprocessing, training, evaluation).
- `tests/`: Cross-project integration, contract, and end-to-end tests.
- `deployment/`: Docker, local-development, and monitoring support.
- `docs/`: Comprehensive project knowledge center (numbered guides 00 through 09).

---

## 2. Medical Data Privacy & Regulatory Boundaries

MIND-DM is designed around **Non-Device Clinical Decision Support (CDS)** principles in compliance with US FDA 21 U.S.C. § 360aaa-1 (Section 520(o)) and CDSCO Medical Device Rules 2017:

1. **ZERO Patient Data in Version Control**:
   - Never commit raw patient records, protected health information (PHI), or identifiable clinical artifacts.
   - All synthetic and test data must use de-identified tokens or pseudonyms.
2. **Statutory Clinical Disclaimer**:
   - Model outputs are advisory aids for Registered Medical Practitioners (RMPs).
   - Never present machine learning inference as an autonomous diagnostic or prescriptive verdict.
3. **Audit Trails & Security**:
   - All security credentials, API keys, and JWT secrets must be loaded via environment variables (`.env`).
   - Do not log sensitive payloads or clinical identifiers.

---

## 3. Development Workflow

### Frontend Development
```bash
cd frontend
npm install
npm run dev
npm run test
npm run build
```

### Backend Development
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\Activate.ps1 on Windows
pip install -e ".[api,inference,dev]"
pytest tests/ -q
uvicorn mind_dm.api.app:app --reload --port 8000
```

### Testing Guidelines
- Run unit and integration tests before opening a pull request.
- Frontend tests are run via `npm run test` (Vitest) and `npm run test:e2e` (Playwright).
- Backend tests are run via `pytest` inside the `backend/` directory.
- Cross-project contracts and integration tests live in `tests/`.

---

## 4. Code Standards & Style
- **Python**: PEP 8 compliance enforced by Ruff. Type hints enforced by mypy.
- **TypeScript**: ESLint, strict TypeScript typing, Tailwind CSS design system tokens.
- **Git Commits**: Conventional Commits format (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`).

---

## 5. Licensing
By contributing to MIND-DM, you agree that your contributions will be licensed under the project's [Apache 2.0 License](LICENSE).
