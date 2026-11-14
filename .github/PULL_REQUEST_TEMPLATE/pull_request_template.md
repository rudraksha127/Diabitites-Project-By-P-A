## Description
Briefly describe the change and its clinical or technical objective.

## Scope of Changes
- [ ] Frontend (`frontend/`)
- [ ] Backend core (`backend/src/mind_dm/`)
- [ ] Research Objective (`backend/src/mind_dm/objectives/`)
- [ ] Research isolation (`research/`, `data/`, `configs/`, `artifacts/`)
- [ ] Documentation (`docs/`)
- [ ] CI/CD & Deployment

## Quality Checklist
- [ ] Frontend tests pass (`cd frontend && npm test`)
- [ ] Frontend builds successfully (`cd frontend && npm run build`)
- [ ] Backend tests pass (`pytest backend/tests/ -q`)
- [ ] No raw patient data or secrets included
- [ ] Non-Device CDS disclaimers intact
