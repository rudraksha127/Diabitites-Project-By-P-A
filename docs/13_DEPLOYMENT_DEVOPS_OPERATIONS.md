# MIND-DM: Production Deployment, CI/CD & Operations Runbook (DOC-13)

**Target Hosting Platforms:** Vercel (Edge Frontend) & Render (FastAPI Backend Container)  
**Containerization:** Multi-Stage Docker Build with Non-Root Security Hardening  
**CI/CD Pipeline:** GitHub Actions Automated Test, Audit & Deployment  
**Operational Target:** 99.9% Uptime, $p95$ Latency $< 200\text{ ms}$, RPO $< 1\text{ hr}$, RTO $< 15\text{ min}$  

---

## 1. Split Hosting Topology Architecture

MIND-DM employs an decoupled cloud hosting architecture separating the static/SSR clinical dashboard from the secure analytical backend:

```mermaid
flowchart TD
    subgraph USERS["End-User Tier"]
        C["Hospital Workstation / Tablet\n(Chrome / Safari / Edge)"]
    end

    subgraph VERCEL["Frontend Tier (Vercel Edge Platform)"]
        V1["Next.js 14 SSR / Edge CDN\n(Global Anycast DNS)"]
        V2["Static Assets & Client Bundles\n(Brotli / HTTP/3 Compressed)"]
    end

    subgraph RENDER["Backend Tier (Render Managed Cloud)"]
        R1["FastAPI Web Service\n(Docker Linux Alpine / Debian Slim)"]
        R2["Gunicorn Process Master + Uvicorn Workers\n(Auto-Scaling & Health Probing)"]
    end

    subgraph DATA_TIER["Persistence & State Tier"]
        DB[("PostgreSQL 16 + TimescaleDB\nAutomated Daily WAL Backups")]
        RD[("Managed Redis 7.x Cache\nRate Limiting & Session Store")]
    end

    C -->|"HTTPS (TLS 1.3)"| V1
    V1 --> V2
    V1 -->|"REST API (mTLS / JWT Auth)"| R1
    R1 --> R2
    R2 --> DB
    R2 --> RD
```

---

## 2. Multi-Stage Production Dockerfile

The backend container utilizes a hardened, multi-stage build to achieve minimal image size and zero-root privileges:

```dockerfile
# -------------------------------------------------------------------
# STAGE 1: Builder
# -------------------------------------------------------------------
FROM python:3.11-slim AS builder

WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt pyproject.toml ./
RUN pip install --no-cache-dir --user -r requirements.txt

# -------------------------------------------------------------------
# STAGE 2: Hardened Runtime
# -------------------------------------------------------------------
FROM python:3.11-slim AS runner

WORKDIR /app

# Create non-root application user
RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -s /bin/bash -m appuser

# Copy installed dependencies from builder
COPY --from=builder /root/.local /home/appuser/.local
ENV PATH=/home/appuser/.local/bin:$PATH

# Copy application source code
COPY --chown=appuser:appgroup backend/src/ ./src/
COPY --chown=appuser:appgroup backend/model_artifacts/ ./model_artifacts/

USER appuser
EXPOSE 8000

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Healthcheck probe
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/system/health || exit 1

CMD ["uvicorn", "src.mind_dm.api.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

---

## 3. Environment Variable Configuration Matrix

| Variable Key | Required | Production Value / Format | Security Classification | Description |
|:---|:---:|:---|:---:|:---|
| `DATABASE_URL` | **Yes** | `postgresql+asyncpg://user:pass@host:5432/mind_dm` | **Secret** (Encrypted) | PostgreSQL primary connection string |
| `JWT_SECRET_KEY` | **Yes** | 64-character hexadecimal cryptorandom string | **Secret** (Encrypted) | Key for signing clinician authentication tokens |
| `ALGORITHM` | **Yes** | `HS256` | Public Config | JWT signature hashing algorithm |
| `CORS_ORIGINS` | **Yes** | `https://mind-dm.vercel.app` | Public Config | Whitelisted frontend origins |
| `MODEL_ARTIFACTS_DIR` | **Yes** | `/app/model_artifacts/v2_production` | Public Config | Path to serialized GBDT model weights |
| `ABDM_CLIENT_ID` | Optional| Ayushman Bharat gateway client ID | **Secret** (Encrypted) | India National Health Grid integration |
| `ABDM_CLIENT_SECRET`| Optional| Ayushman Bharat client secret key | **Secret** (Encrypted) | ABDM authentication secret |
| `SENTRY_DSN` | Optional| `https://key@sentry.io/project` | Semi-Private | Distributed crash reporting and APM telemetry |

---

## 4. Automated CI/CD Pipeline (GitHub Actions)

Every pull request and merge to `main` executes a 4-stage automated gate:

```mermaid
flowchart LR
    A["git push"] --> B["Stage 1: Lint & Typecheck\n(Ruff, ESLint, Mypy, TSC)"]
    B --> C["Stage 2: Test & Coverage\n(Pytest >= 85%, Playwright E2E)"]
    C --> D["Stage 3: Security Scan\n(Trivy CVEs, Bandit, CodeQL)"]
    D --> E["Stage 4: Automated Deploy\n(Vercel Edge + Render Hook)"]
```

1. **Static Analysis Gate:** Zero Ruff linting errors; 100% strict TypeScript type checking (`noImplicitAny: true`).
2. **Automated Testing Gate:** Execution of 240+ unit and integration tests across data engineering and model inference pipelines; minimum statement coverage threshold $\ge 85\%$.
3. **Security Audit Gate:** Automated dependency vulnerability auditing (`pip-audit`, `npm audit`) blocking any CVE with CVSS score $\ge 7.0$.
4. **Zero-Downtime Deployment:** Render performs blue/green container substitution; Vercel performs instant immutable edge routing.

---

## 5. Site Reliability Engineering (SRE) Runbook

### 5.1 Service Degradation & Fallback Policies
- **Database Connection Saturation:** If connection pool exhaustion occurs, PgBouncer activates queue throttling; the API returns HTTP 429 rather than terminating connections.
- **Model Service Timeout:** If inference latency exceeds $500\text{ ms}$, the system falls back to the statistical AR(4) autoregressive baseline, appending a visual badge: `baseline_fallback: true`.
- **Sensor Telemetry Interruption:** If no CGM packets arrive for $> 60\text{ minutes}$, the health workspace flags the patient as `offline_sensor` and halts acute trend alerts.

### 5.2 Disaster Recovery (DR) Protocols
- **Recovery Point Objective (RPO):** $< 1\text{ hour}$ via continuous PostgreSQL Write-Ahead Logging (WAL) archived to encrypted multi-region cloud buckets.
- **Recovery Time Objective (RTO):** $< 15\text{ minutes}$ through automated container redeployment scripts and point-in-time database snapshot restoration.
