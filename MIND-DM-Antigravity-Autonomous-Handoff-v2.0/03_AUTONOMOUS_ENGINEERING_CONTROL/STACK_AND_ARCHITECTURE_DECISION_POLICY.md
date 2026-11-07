# Stack and Architecture Decision Policy

## Non-negotiable approach

The repository audit comes first. The package intentionally does not force a technology stack. Reuse an existing healthy stack, avoid unnecessary rewrites and document every consequential change in an Architecture Decision Record (ADR).

## Evaluation dimensions

Score alternatives against:
1. Fit to existing code and team knowledge.
2. Security and privacy controls for sensitive clinical data.
3. Maintainability, typed contracts, testing ecosystem and developer experience.
4. Data ingestion, longitudinal/event data and model-serving requirements.
5. Interoperability adapter support (FHIR/ABDM when justified).
6. Deployment portability and operational simplicity.
7. Performance at measured pilot scale.
8. Cost, vendor lock-in and support lifecycle.
9. Accessibility, responsive UI and browser automation support.
10. Upgrade and migration risk.

## Candidate technologies (not mandatory)

- Web UI: React / Next.js / other repository-aligned framework.
- API/backend: Python FastAPI / Django / Node.js / other justified framework.
- Relational source of truth: PostgreSQL or suitable existing relational DB.
- Time-series support: relational partitioning/extensions or dedicated store only when workload justifies it.
- ML: Python, scikit-learn, XGBoost/CatBoost/LightGBM, PyTorch; use only what the experiment requires.
- Model tracking: MLflow or equivalent if justified.
- Async tasks/cache: Redis/queue only if background workload needs it.
- Blob storage: S3-compatible object store or managed equivalent for approved documents/model artifacts; encrypt and restrict access.
- Tests: existing unit/integration framework; Playwright for E2E; Chrome DevTools MCP via Antigravity `/browser` when available.
- Operations: Docker, CI pipeline, managed secrets, logs/metrics/traces, backups and infrastructure as code where appropriate.

## ADR requirement

For each major choice state: context, alternatives, constraints, selected option, why best for this product, evidence, trade-offs, migration impact, security/privacy implications, operational cost, reversibility and revisit trigger. Never state a candidate stack is selected until an ADR and repository evidence exist.
