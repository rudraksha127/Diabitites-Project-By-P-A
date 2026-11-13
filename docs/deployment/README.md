# Deployment & Migration Workstream

This folder records the verified plan for separating MIND-DM into independently deployable frontend and backend applications while preserving one GitHub repository.

## Prompt sequence

| Prompt | Scope | Output |
|---|---|---|
| **01 — Audit** | Inspect current paths, imports, runtime dependencies, tests, CI and deployment contracts | [Repository audit and migration map](PROMPT_01_REPOSITORY_AUDIT_AND_MIGRATION_MAP.md) |
| **02 — Backend separation** | Move the Python application into a self-contained `backend/` root and preserve its runtime contract | Backend package and migration checks |
| **03 — Frontend separation** | Organize the React/Vite application under a self-contained `frontend/` root with feature-owned pages | Frontend package and build checks |
| **04 — Deployment readiness** | Configure Vercel, Render, environment variables, CORS, health checks and CI paths | Deployment configuration and smoke tests |

## Deployment target

- **Vercel project root:** `frontend/`
- **Render service root:** `backend/`
- **Shared repository:** documentation, research material, protected dataset manifests and CI remain at repository root.

## Safety rule

Prompts 02–04 must follow the migration map and acceptance gates in Prompt 01. Do not delete, relocate or rename a file until its imports, runtime use, CI references, Docker context and test assumptions have been checked.

The workstream is not complete until both services build independently from their selected roots and the repository-wide test suite still passes.


## Migration sequence

- [Prompt 01 — repository audit and migration map](PROMPT_01_REPOSITORY_AUDIT_AND_MIGRATION_MAP.md)
- [Prompt 02 — backend service-root separation](PROMPT_02_BACKEND_SEPARATION.md)
- Prompt 03 — frontend service-root and URL configuration
- Prompt 04 — Vercel/Render deployment and release pipeline
