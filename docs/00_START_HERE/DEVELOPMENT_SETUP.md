# Development Setup

## Prerequisites

### Required
- **Git** ≥ 2.40
- **Python** 3.11 or 3.12
- **Node.js** ≥ 20 (LTS recommended)
- **PostgreSQL** 16 (for full backend features)
- **Docker** ≥ 24 (optional, for containerized dev)

### Recommended
- **VS Code** with extensions: Python, Pylance, TypeScript, Tailwind CSS, ES7+ React
- **uv** (fast Python package manager): `pip install uv`
- **GitHub CLI** (`gh`) for PR workflow

---

## Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
# → http://localhost:5173

# Run tests
npm run test           # Unit tests (Vitest)
npm run test:e2e       # E2E tests (Playwright)

# Type check
npx tsc --noEmit

# Build for production
npm run build
# → outputs to dist/
```

### Environment Variables
Copy `frontend/.env.example` to `frontend/.env.local`:
```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## Backend Setup

### Option 1: Local Python (Recommended for Development)

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install uv for faster installs
pip install uv

# Install in development mode with all extras
uv pip install -e ".[dev,api,inference,training]"

# Or with pip
pip install -e ".[dev,api,inference,training]"

# Set up environment
cp .env.example .env
# Edit .env with your settings

# Run database migrations
python scripts/ops/run_migrations.py

# Start development server
uvicorn mind_dm.api.app:app --reload --host 0.0.0.0 --port 8000
# → http://localhost:8000
# → Swagger UI: http://localhost:8000/docs
# → Health: http://localhost:8000/health
```

### Option 2: Docker Compose (Full Stack)

```bash
# From repository root
docker-compose up -d
# Frontend: http://localhost:5173
# Backend: http://localhost:8000
# PostgreSQL: localhost:5432
```

### Option 3: Backend Only with Docker

```bash
cd backend
docker build -t mind-dm-backend .
docker run -p 8000:8000 --env-file .env mind-dm-backend
```

---

## Database Setup

### PostgreSQL (Required for Full Features)

```bash
# Install PostgreSQL 16
# Create database and user
createdb mind_dm
createuser -P mind_dm_user

# Or use Docker
docker run -d \
  --name mind-dm-db \
  -e POSTGRES_DB=mind_dm \
  -e POSTGRES_USER=mind_dm_user \
  -e POSTGRES_PASSWORD=secure_password \
  -p 5432:5432 \
  postgres:16
```

### Update Backend Config
Edit `backend/.env`:
```env
DATABASE_URL=postgresql+asyncpg://mind_dm_user:secure_password@localhost:5432/mind_dm
```

### Run Migrations
```bash
cd backend
alembic upgrade head
```

### Mock Mode (No Database)
For quick API testing without PostgreSQL:
```env
DATABASE_URL=sqlite+aiosqlite:///./test.db
MOCK_MODE=true
```

---

## Running Tests

### Backend Tests
```bash
cd backend

# All tests
pytest

# Specific categories
pytest -m unit           # Fast unit tests
pytest -m integration    # Integration tests
pytest -m contracts      # Contract/schema tests
pytest -m "not slow"     # Skip slow tests

# With coverage
pytest --cov=mind_dm --cov-report=html

# Specific test file
pytest tests/unit/test_specific.py -v
```

### Frontend Tests
```bash
cd frontend

# Unit tests
npm run test

# E2E tests (requires running backend)
npm run test:e2e

# E2E with UI
npx playwright test --ui
```

---

## Code Quality

### Backend
```bash
cd backend

# Lint
ruff check src/ tests/

# Format
ruff format src/ tests/

# Type check
mypy src/

# Pre-commit (install once: pre-commit install)
pre-commit run --all-files
```

### Frontend
```bash
cd frontend

# Lint
npm run lint

# Format
npm run format

# Type check
npx tsc --noEmit
```

---

## IDE Configuration

### VS Code Settings (`.vscode/settings.json`)
```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/backend/.venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.ruffEnabled": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": "explicit"
  },
  "typescript.tsdk": "frontend/node_modules/typescript/lib"
}
```

### Recommended Extensions
- Python / Pylance
- Ruff
- TypeScript Vue Plugin (Volar)
- Tailwind CSS IntelliSense
- ES7+ React/Redux/React-Native snippets
- Playwright Test for VSCode

---

## Troubleshooting

### Port Conflicts
- Frontend default: 5173
- Backend default: 8000
- PostgreSQL default: 5432
- Change in respective config files if needed

### Module Import Errors
```bash
# Backend: ensure editable install
cd backend && pip install -e .

# Frontend: clear cache
cd frontend && rm -rf node_modules package-lock.json && npm install
```

### Database Connection Issues
1. Check PostgreSQL is running: `docker ps` or `systemctl status postgresql`
2. Verify `DATABASE_URL` in `.env`
3. Run migrations: `alembic upgrade head`
4. Check firewall/security groups for cloud databases

### Mypy Errors on Dependencies
Add to `pyproject.toml` under `[[tool.mypy.overrides]]`:
```toml
module = ["problematic_package.*"]
ignore_missing_imports = true
```

---

## Useful Commands

```bash
# View backend logs
docker-compose logs -f backend

# Reset database
cd backend && alembic downgrade base && alembic upgrade head

# Generate new migration
cd backend && alembic revision --autogenerate -m "description"

# Update dependencies
cd backend && uv pip install --upgrade -e ".[dev,api,inference,training]"
cd frontend && npm update

# Check for security vulnerabilities
cd backend && pip-audit
cd frontend && npm audit
```