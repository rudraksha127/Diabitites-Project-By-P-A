# Backend Architecture

## Overview

The backend is a **FastAPI** application deployed independently to **Render**. It serves as the clinical decision support API for the MIND-DM frontend and provides research-grade model inference.

## Design Principles

1. **Stateless API**: Horizontal scaling via multiple workers
2. **Async First**: `async/await` throughout for I/O concurrency
3. **Dependency Injection**: FastAPI `Depends` for testability
4. **Schema-First**: Pydantic models for request/response validation
5. **Observability**: Structured logging, metrics, tracing built-in
6. **Security by Default**: Auth, RBAC, rate limiting on all routes

## Application Structure

```
backend/src/mind_dm/
├── api/                    # FastAPI application layer
│   ├── app.py              # ASGI app factory, lifespan, middleware
│   ├── routes/             # Route modules (one per domain)
│   │   ├── patients.py     # Patient registry CRUD
│   │   ├── timeline.py     # Longitudinal health timeline
│   │   ├── medications.py  # Medication ledger, adherence
│   │   ├── risk.py         # Risk prediction, explanations
│   │   ├── alerts.py       # Early warnings, alert management
│   │   ├── quality.py      # Data quality reports
│   │   ├── review.py       # Clinical review queue
│   │   └── health.py       # Health probes
│   ├── middleware/         # Auth, logging, rate limit, errors
│   ├── dependencies/       # FastAPI Depends providers
│   ├── schemas/            # Request/response Pydantic models
│   └── errors/             # Exception handlers, error codes
├── core/                   # Configuration & foundation
│   ├── config.py           # Pydantic Settings (env-based)
│   ├── logging.py          # Structured JSON logging setup
│   ├── security.py         # JWT, password hashing, crypto
│   └── constants.py        # Application-wide constants
├── clinical/               # Clinical domain services
│   ├── consultation.py     # Consultation service, review queue
│   ├── patient_service.py  # Patient business logic
│   └── schemas.py          # Clinical domain models
├── security/               # Security infrastructure
│   ├── auth.py             # JWT creation/validation
│   ├── rbac.py             # Role-based access control
│   ├── rate_limiter.py     # Sliding window rate limiting
│   ├── phi_sanitizer.py    # PHI removal from logs/exports
│   └── audit.py            # Immutable audit logging
├── client/                 # External service clients
│   ├── abdm.py             # ABDM M1/M2/M3 client
│   ├── fhir.py             # FHIR R4 client
│   └── http.py             # Base async HTTP client
├── data/                   # Data access layer
│   ├── schemas/            # Canonical data schemas (Pydantic)
│   ├── ingestion/          # Ingestion adapters, validation
│   ├── normalization/      # Unit conversion, standardization
│   ├── quality/            # Data quality assessment
│   ├── sequence/           # Sequence processing utilities
│   └── cohort/             # Cohort definition, querying
├── data_platform/          # Database infrastructure
│   ├── database.py         # SQLAlchemy async engine, session
│   ├── models/             # ORM models (declarative)
│   └── migrations/         # Alembic migrations
├── data_engineering/       # Reusable data quality pipeline
│   ├── adapters/           # Source-specific adapters
│   ├── missingness/        # Missingness pattern analysis
│   ├── signal_quality/     # Artifact detection, SNR
│   ├── temporal/           # Timestamp alignment, irregular time
│   ├── normalization/      # Unit conversion, reference ranges
│   ├── imputation/         # Imputation strategies + uncertainty
│   └── pipeline/           # Composable pipeline framework
├── feature_engineering/    # Clinical time series features
│   ├── glucose/            # Glucose-specific features
│   ├── medication/         # Medication context features
│   ├── temporal/           # Rolling windows, trends
│   └── patient/            # Static patient features
├── medications/            # Medication reference services
│   ├── atc.py              # ATC hierarchy, search
│   ├── interactions.py     # Drug-drug interaction matrix
│   ├── templates.py        # Standard regimens, dose ranges
│   └── matching.py         # Fuzzy medication matching
├── models/                 # Shared model architectures
│   ├── baselines/          # Logistic, Cox, landmarking
│   ├── boosting/           # XGBoost, LightGBM, CatBoost wrappers
│   ├── fusion/             # Temporal Fusion Transformer
│   ├── gru/                # GRU variants
│   ├── lstm/               # LSTM variants
│   ├── irregular_time/     # Continuous-time models
│   └── recurrent/          # Shared recurrent components
├── training/               # Training infrastructure
│   ├── trainer.py          # Base trainer class
│   ├── callbacks/          # Early stopping, checkpointing, logging
│   ├── metrics/            # Training metrics tracking
│   └── distributed/        # Multi-GPU (if needed)
├── optimization/           # Hyperparameter optimization
│   ├── optuna_integration.py
│   ├── search_spaces.py
│   └── pruning.py
├── evaluation/             # Model evaluation
│   ├── metrics.py          # AUROC, AUPRC, ECE, Brier, etc.
│   ├── calibration.py      # Temperature, isotonic, conformal
│   ├── sufficiency.py      # Data sufficiency assessment
│   └── clinical.py         # Decision curves, net benefit
├── explainability/         # Model explanations
│   ├── shap.py             # TreeSHAP, DeepSHAP wrappers
│   ├── attention.py        # Attention visualization
│   ├── counterfactual.py   # What-if analysis
│   └── linting.py          # Non-causal pattern detection
├── inference/              # Inference serving
│   ├── gateway.py          # Model registry, loading, caching
│   ├── batching.py         # Dynamic batching
│   ├── shadow.py           # Shadow mode concordance
│   └── fallback.py         # Graceful degradation
├── risk_engine/            # Clinical risk calculation
│   ├── rules.py            # Clinical guardrails, thresholds
│   ├── aggregation.py      # Multi-target risk combination
│   └── stratification.py   # Risk level mapping
├── patient_portal/         # Patient-facing services
│   ├── consent.py          # Consent management
│   ├── data_access.py      # Patient data export (FHIR)
│   └── notifications.py    # Alert notifications
├── registry/               # Model & service registry
│   ├── model_registry.py   # Versioned model storage
│   ├── service_registry.py # Service discovery
│   └── health.py           # Dependency health checks
├── mlops/                  # Model lifecycle
│   ├── drift.py            # Data/concept drift detection
│   ├── monitoring.py       # Performance monitoring
│   ├── promotion.py        # Champion/challenger workflow
│   └── retraining.py       # Automated retraining triggers
├── labeling/               # Data labeling infrastructure
├── experiments/            # Experiment tracking
├── track_a_cgm/            # Track A (CGM) specific logic
├── track_b_t2d/            # Track B (T2D) specific logic
├── utils/                  # Shared utilities
│   ├── reproducibility.py  # Seeding, deterministic ops
│   ├── crypto.py           # Hashing, encryption helpers
│   └── datetime.py         # Timezone, parsing utilities
└── objectives/             # Five research objectives
    ├── objective_01_medication_monitoring/
    ├── objective_02_data_quality/
    ├── objective_03_medication_response/
    ├── objective_04_risk_prediction/
    └── objective_05_digital_decision_support/
```

## Key Components

### ASGI Application Factory
```python
# backend/src/mind_dm/api/app.py
def create_app() -> FastAPI:
    app = FastAPI(
        title="MIND-DM Clinical Decision Support API",
        version="2.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/api/v1/openapi.json",
    )
    
    # Middleware (order matters)
    app.add_middleware(CORSMiddleware, ...)
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(AuthMiddleware)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(ErrorHandlingMiddleware)
    
    # Routes
    app.include_router(patients.router, prefix="/api/v1")
    app.include_router(timeline.router, prefix="/api/v1")
    app.include_router(medications.router, prefix="/api/v1")
    app.include_router(risk.router, prefix="/api/v1")
    app.include_router(alerts.router, prefix="/api/v1")
    app.include_router(quality.router, prefix="/api/v1")
    app.include_router(review.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")
    
    return app

# ASGI entry point
app = create_app()
```

### Configuration (Pydantic Settings)
```python
# backend/src/mind_dm/core/config.py
class Settings(BaseSettings):
    # Application
    APP_NAME: str = "MIND-DM"
    ENVIRONMENT: str = "development"  # development | staging | production
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: PostgresDsn
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Security
    SECRET_KEY: str
    JWT_ALGORITHM: str = "RS256"
    JWT_PRIVATE_KEY: str
    JWT_PUBLIC_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    
    # External Services
    ABDM_BASE_URL: str
    ABDM_CLIENT_ID: str
    ABDM_CLIENT_SECRET: str
    FHIR_BASE_URL: str
    
    # Model Serving
    MODEL_ARTIFACTS_PATH: Path
    SHADOW_MODE_ENABLED: bool = True
    INFERENCE_CACHE_TTL_SECONDS: int = 300
    
    # Monitoring
    SENTRY_DSN: Optional[str] = None
    PROMETHEUS_METRICS_ENABLED: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

settings = Settings()
```

### Database Models (SQLAlchemy 2.0 Async)
```python
# backend/src/mind_dm/data_platform/models/patient.py
class Patient(Base):
    __tablename__ = "patients"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    mrn: Mapped[str] = mapped_column(unique=True, index=True)
    pseudonym_hash: Mapped[str] = mapped_column(index=True)  # HMAC-SHA256
    date_of_birth: Mapped[date]
    sex: Mapped[Sex]
    diabetes_type: Mapped[DiabetesType]
    diagnosis_date: Mapped[date]
    consent_status: Mapped[ConsentStatus]
    consent_date: Mapped[Optional[datetime]]
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now())
    
    # Relationships
    observations: Mapped[List["Observation"]] = relationship(back_populates="patient")
    medications: Mapped[List["MedicationEvent"]] = relationship(back_populates="patient")
    risk_predictions: Mapped[List["RiskPrediction"]] = relationship(back_populates="patient")
    alerts: Mapped[List["Alert"]] = relationship(back_populates="patient")
```

### Dependency Injection
```python
# backend/src/mind_dm/api/dependencies.py
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    token = credentials.credentials
    payload = decode_jwt(token)
    user = await db.get(User, payload["sub"])
    if not user or not user.is_active:
        raise HTTPException(401, "Invalid credentials")
    return user

def require_role(*roles: Role):
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "Insufficient permissions")
        return user
    return checker

# Usage in routes
@router.get("/patients/{patient_id}/risk")
async def get_risk(
    patient_id: UUID,
    user: User = Depends(require_role(Role.CLINICIAN, Role.CARE_COORDINATOR)),
    db: AsyncSession = Depends(get_db),
):
    # Verify patient access
    await verify_patient_access(user, patient_id, db)
    return await risk_service.get_risk_estimate(patient_id, db)
```

## API Design Patterns

### Response Envelope
```python
class ApiResponse(BaseModel, Generic[T]):
    success: bool
    data: Optional[T] = None
    error: Optional[ApiError] = None
    meta: Optional[ResponseMeta] = None

class ApiError(BaseModel):
    code: str
    message: str
    details: Optional[dict] = None

class ResponseMeta(BaseModel):
    request_id: str
    timestamp: datetime
    version: str
    deprecated: bool = False
```

### Pagination
```python
class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
```

### Versioning
- URL: `/api/v1/`
- Headers: `API-Version: 1`
- Deprecation: `Sunset` header + `deprecated: true` in meta

## Error Handling

### Exception Hierarchy
```python
class MindDmException(Exception):
    code: str
    status_code: int = 500
    details: dict = {}

class ValidationError(MindDmException):
    status_code = 422
    code = "VALIDATION_ERROR"

class NotFoundError(MindDmException):
    status_code = 404
    code = "NOT_FOUND"

class AuthorizationError(MindDmException):
    status_code = 403
    code = "FORBIDDEN"

class InferenceError(MindDmException):
    status_code = 503
    code = "INFERENCE_UNAVAILABLE"
```

### Global Exception Handler
```python
@app.exception_handler(MindDmException)
async def mind_dm_exception_handler(request: Request, exc: MindDmException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiResponse(
            success=False,
            error=ApiError(code=exc.code, message=str(exc), details=exc.details),
            meta=ResponseMeta(request_id=request.state.request_id, timestamp=now()),
        ).model_dump(),
    )
```

## Testing Strategy

### Unit Tests
- Test individual functions/classes in isolation
- Mock all external dependencies (DB, HTTP, models)
- Location: `backend/tests/unit/`, `backend/tests/<module>/`

### Integration Tests
- Test API endpoints with test database
- Use `httpx.AsyncClient` with `ASGITransport`
- Location: `backend/tests/integration/`, `backend/tests/api/`

### Contract Tests
- Validate request/response against OpenAPI schema
- Test schema evolution backward compatibility
- Location: `backend/tests/contracts/`

### Fixtures
```python
# backend/tests/conftest.py
@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client

@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session

@pytest.fixture
def mock_model_registry():
    with patch("mind_dm.inference.gateway.ModelRegistry") as mock:
        yield mock
```

## Performance Considerations

### Connection Pooling
- SQLAlchemy async pool: `pool_size=20, max_overflow=10`
- PgBouncer in production for additional multiplexing

### Caching
- Inference results: Redis (TTL based on data freshness)
- Patient context: In-memory LRU (short TTL)
- Model artifacts: Loaded once per worker at startup

### Async Patterns
- `asyncio.gather` for parallel independent queries
- `asyncio.to_thread` for CPU-bound preprocessing
- Streaming responses for large payloads

### Database Optimization
- Composite indexes on query patterns
- Materialized views for complex aggregations
- Partitioning for time-series tables (observations, predictions)

## Deployment Configuration

### Render (Procfile)
```
web: gunicorn mind_dm.api.app:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT --timeout 120
release: python scripts/ops/run_migrations.py
```

### Environment Variables (Render Dashboard)
| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `SECRET_KEY` | JWT signing key (base64) | Yes |
| `JWT_PRIVATE_KEY` | RS256 private key (PEM) | Yes |
| `JWT_PUBLIC_KEY` | RS256 public key (PEM) | Yes |
| `ABDM_CLIENT_ID` | ABDM client ID | Staging/Prod |
| `ABDM_CLIENT_SECRET` | ABDM client secret | Staging/Prod |
| `MODEL_ARTIFACTS_PATH` | Path to model artifacts | Yes |
| `SENTRY_DSN` | Error tracking | Optional |

### Health Checks
- **Liveness**: `GET /health/live` → 200 if process alive
- **Readiness**: `GET /health/ready` → 200 if DB + model registry accessible
- **Deep**: `GET /health/deep` → Full dependency check (slower)