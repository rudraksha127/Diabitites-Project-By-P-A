"""MIND-DM Model Serving & Shadow-Mode REST API Routes (V2-P43).

Statutory Invariants & Acceptance Gates:
1. Pinned Research Model:
   - Evaluates parsimonious CatBoost champion (`v2.0-parsimonious-catboost-trial01`).
   - Temperature scaling calibrator ($T = 0.849$), conformal set generation ($\alpha = 0.10$).
2. Shadow-Mode Execution (INV-SHADOW):
   - Background execution without direct clinical workflow modification.
   - Live concordance tracking against clinician actions.
3. Strict Zero-PHI Shadow Logging:
   - Pseudonymized HMAC-SHA256 patient identifiers. Zero names, phones, Aadhaar in shadow logs.
4. Resilient Fallback & High Availability:
   - Circuit breaker and try-except isolation; fall back to deterministic clinical heuristics
     to prevent outpatient EHR downtime.
5. Non-Device CDS (US FDA 520(o) | CDSCO MDR 2017):
   - is_diagnostic: false; permanent non-diagnostic disclaimers.
"""

from __future__ import annotations

from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from mind_dm.api.errors import ForbiddenException
from mind_dm.inference.models import (
    ConcordanceAnalyticsResponse,
    InferencePredictionRequest,
    InferencePredictionResponse,
    PinnedModelMetadata,
    ShadowInferenceLogEntry,
)
from mind_dm.inference.service import inference_gateway_service
from mind_dm.security.authorization import get_current_user
from mind_dm.security.models import UserRole, UserSecurityContext

router = APIRouter(prefix="/api/v1/inference", tags=["Model Serving & Shadow Mode"])


class CircuitBreakerToggleRequest(BaseModel):
    """Payload to toggle circuit breaker state."""
    active: bool = Field(..., description="True to trip circuit breaker (force fallback), False to resume normal ML inference")


@router.get(
    "/model-info",
    response_model=PinnedModelMetadata,
    summary="Get Pinned Champion Model Specification & Status",
    status_code=status.HTTP_200_OK,
)
def get_model_info(
    actor: UserSecurityContext = Depends(get_current_user),
) -> PinnedModelMetadata:
    """Retrieve frozen model card specifications, hyperparameter hash, cutoffs, and operational mode."""
    return inference_gateway_service.get_model_metadata()


@router.post(
    "/predict",
    response_model=InferencePredictionResponse,
    summary="Run Model Inference with Data Sufficiency & Conformal Bounds",
    status_code=status.HTTP_200_OK,
)
def predict(
    req: InferencePredictionRequest,
    actor: UserSecurityContext = Depends(get_current_user),
) -> InferencePredictionResponse:
    """Evaluate patient features using pinned research model with automated data sufficiency interception and resilient fallback."""
    # Patient role is forbidden from requesting direct model inference
    if actor.has_role(UserRole.ROLE_PATIENT_VIEWER):
        raise ForbiddenException(detail="Direct model inference is not accessible to patient portal accounts.")

    return inference_gateway_service.evaluate_inference(
        tenant_id=actor.tenant_id,
        req=req,
        actor=actor,
    )


@router.post(
    "/shadow/trigger",
    response_model=InferencePredictionResponse,
    summary="Trigger Shadow Evaluation for Encounter",
    status_code=status.HTTP_200_OK,
)
def trigger_shadow_inference(
    req: InferencePredictionRequest,
    actor: UserSecurityContext = Depends(get_current_user),
) -> InferencePredictionResponse:
    """Trigger background shadow inference for an encounter; creates zero-PHI shadow log entry."""
    if actor.has_role(UserRole.ROLE_PATIENT_VIEWER):
        raise ForbiddenException(detail="Shadow inference is not accessible to patient portal accounts.")

    # Force shadow mode flag
    req.shadow_mode = True
    return inference_gateway_service.evaluate_inference(
        tenant_id=actor.tenant_id,
        req=req,
        actor=actor,
    )


@router.get(
    "/shadow/logs",
    response_model=List[ShadowInferenceLogEntry],
    summary="Retrieve Zero-PHI Shadow Execution Logs",
    status_code=status.HTTP_200_OK,
)
def list_shadow_logs(
    limit: int = Query(50, ge=1, le=200, description="Max entries to return"),
    clinical_tier: Optional[str] = Query(None, description="Optional tier filter (RED, AMBER, GREEN, ABSTAINED)"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> List[ShadowInferenceLogEntry]:
    """Retrieve scrubbed, pseudonymized shadow inference logs (Zero PHI; restricted to RMP, Safety Officer, Admin)."""
    return inference_gateway_service.list_shadow_logs(
        tenant_id=actor.tenant_id,
        actor=actor,
        limit=limit,
        clinical_tier=clinical_tier,
    )


@router.get(
    "/shadow/concordance",
    response_model=ConcordanceAnalyticsResponse,
    summary="Get Live Concordance Analytics and Latency Metrics",
    status_code=status.HTTP_200_OK,
)
def get_concordance_analytics(
    actor: UserSecurityContext = Depends(get_current_user),
) -> ConcordanceAnalyticsResponse:
    """Compute live concordance metrics between shadow predictions and treating clinician actions."""
    return inference_gateway_service.get_concordance_analytics(
        tenant_id=actor.tenant_id,
        actor=actor,
    )


@router.post(
    "/circuit-breaker/toggle",
    summary="Toggle Inference Circuit Breaker",
    status_code=status.HTTP_200_OK,
)
def toggle_circuit_breaker(
    req: CircuitBreakerToggleRequest,
    actor: UserSecurityContext = Depends(get_current_user),
) -> dict:
    """Manually trip or reset circuit breaker to verify resilient fallback (Admin / Safety Officer only)."""
    new_state = inference_gateway_service.set_circuit_breaker(active=req.active, actor=actor)
    return {
        "status": "success",
        "circuit_breaker_active": new_state,
        "message": "Circuit breaker is ACTIVE. Traffic routed to resilient fallback." if new_state else "Circuit breaker is RESET. Normal ML inference active.",
    }
