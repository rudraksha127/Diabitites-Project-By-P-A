# Objective 05: Digital Decision Support

## Research Question
**How can evidence-backed AI indicators be presented for timely clinician review?**

## Overview
This objective transforms model outputs and clinical data into actionable, clinician-reviewable decision support. It bridges the gap between raw predictions and clinical decisions through calibrated risk estimates, contextual early warnings, clinical review workflows, and continuous monitoring.

## Problem Statement
Raw model predictions are not clinical decisions. Clinicians need:
- Context: Why this risk? What's the evidence?
- Uncertainty: How confident? When should I not trust this?
- Actionability: What should I do? What are the options?
- Auditability: Why did the model say this? What did I decide?

## Inputs
| Source | Content |
|--------|---------|
| Objective 04 | Risk scores, prediction sets, explanations, model artifacts |
| Objective 01 | Medication ledger, adherence, active medications |
| Objective 02 | Data quality reports, signal quality, missingness |
| Objective 03 | Response assessments, adherence-response |
| Patient Registry | Demographics, care team, contact info, consent status |
| Clinician Actions | Accept/reject/modify warnings, annotations, care plan updates |

## Processing Pipeline

### 1. Inference Serving (`inference/`)
- **Low-Latency Inference**: <5ms p99 for single prediction
- **Batching**: Dynamic batching for throughput
- **Model Registry**: Versioned models with A/B testing support
- **Shadow Mode**: Background predictions for concordance auditing
- **Caching**: Patient-level cache with TTL based on data freshness
- **Fallback**: Graceful degradation to simpler models / rules

### 2. Risk Engine (`risk_engine/`)
- **Rule-Based Guardrails**: Clinical rules that override/modify ML risk
  - e.g., "Always flag if glucose > 300 mg/dL regardless of model"
  - e.g., "Suppress hypoglycemia risk if no insulin/SU on board"
- **Risk Aggregation**: Combine multiple model outputs + rules
- **Clinical Context Injection**: Current medications, recent labs, allergies
- **Risk Stratification**: LOW / MODERATE / HIGH / CRITICAL with definitions

### 3. Early Warnings (`early_warnings/`)
- **Threshold Alerts**: Configurable per target, per risk level
- **Pattern Alerts**: Sustained trends, accelerating deterioration
- **Deduplication**: Group related alerts, suppress flaps
- **Prioritization**: Clinical urgency + risk level + data quality
- **Alert Payload**: Risk score, key drivers, supporting observations, suggested actions

### 4. Uncertainty Quantification (`uncertainty/`)
- **Prediction Intervals**: From conformal prediction (Objective 04)
- **Abstention**: Withhold prediction when data sufficiency < threshold
- **Model Uncertainty**: Ensemble variance, MC dropout (if enabled)
- **Data Uncertainty**: Propagated from Objective 02 quality flags
- **Communication**: Visual uncertainty bands, "insufficient data" badges

### 5. Clinical Review (`clinical_review/`)
- **Review Queue**: Prioritized worklist for clinicians
- **Evidence Package**: Risk score + drivers + raw observations + medication context
- **Annotation Interface**: Accept / Reject / Modify + free-text rationale
- **Triage Rules**: Auto-resolve low-risk, escalate high-risk
- **SLA Tracking**: Time-to-review, time-to-action metrics

### 6. Feedback Loop (`feedback/`)
- **Clinician Actions Capture**: Structured logging of all review decisions
- **Concordance Metrics**: Model vs. clinician agreement rates
- **Feedback Dataset**: Labeled examples for retraining
- **Drift Detection**: Monitor concordance over time
- **Active Learning**: Flag uncertain predictions for priority review

### 7. Monitoring (`monitoring/`)
- **Data Drift**: Input feature distribution shifts
- **Concept Drift**: Prediction-outcome relationship changes
- **Performance Monitoring**: AUROC, calibration on recent labels
- **Operational Metrics**: Latency, error rates, alert volumes
- **Alert Fatigue**: Alerts per clinician, override rates, dismissal rates

## Outputs
| Artifact | Description |
|----------|-------------|
| `RiskEstimate` | Calibrated risk + uncertainty + explanation (for frontend) |
| `EarlyWarningAlert` | Prioritized alert with evidence package |
| `ReviewQueueItem` | Structured item for clinical review |
| `AuditRecord` | Immutable log of prediction, review, action |
| `MonitoringReport` | Drift, performance, operational metrics |
| `FeedbackDataset` | Clinician-labeled examples for retraining |

## Risk Estimate Schema (Frontend API)
```python
class RiskEstimate:
    patient_id: str
    generated_at: datetime
    horizons: Dict[int, HorizonRisk]  # 7, 14, 30 days
    overall_level: RiskLevel  # LOW | MODERATE | HIGH | CRITICAL
    data_quality_summary: DataQualitySummary
    medication_context: MedicationContext
    explanations: ExplanationBundle
    
class HorizonRisk:
    targets: Dict[str, TargetRisk]  # hypoglycemia, hyperglycemia, etc.
    composite_score: float
    prediction_set: Optional[PredictionSet]
    abstained: bool
    abstention_reason: Optional[str]

class EarlyWarningAlert:
    alert_id: str
    patient_id: str
    triggered_at: datetime
    alert_type: AlertType  # THRESHOLD | PATTERN | COMPOSITE
    severity: AlertSeverity  # INFO | WARNING | URGENT | CRITICAL
    target: str  # hypoglycemia, hyperglycemia, instability, etc.
    risk_estimate: TargetRisk
    supporting_evidence: EvidencePackage
    suggested_actions: List[SuggestedAction]
    deduplication_key: str
    status: AlertStatus  # ACTIVE | ACKNOWLEDGED | RESOLVED | SUPPRESSED
```

## Shared Modules Used
- `mind_dm.inference` - Inference gateway, model registry, shadow mode
- `mind_dm.risk_engine` - Risk calculation, clinical rules, guardrails
- `mind_dm.evaluation` - Conformal prediction, data sufficiency
- `mind_dm.explainability` - SHAP, attribution for evidence packages
- `mind_dm.patient_portal` - Patient-facing services
- `mind_dm.registry` - Model/service registry
- `mind_dm.mlops` - Drift detection, monitoring, retraining triggers
- `mind_dm.security` - PHI sanitization, audit logging, RBAC

## Integration Points
- **← Objective 04**: Risk scores, explanations, model artifacts
- **← Objectives 01-03**: Context for evidence packages
- **→ Frontend**: REST API `/api/v1/risk`, `/api/v1/alerts`, `/api/v1/review-queue`
- **→ Audit**: Immutable audit log for every prediction and clinician action

## Clinical Review Workflow
```
1. Alert generated → enters Review Queue (prioritized by severity + risk)
2. Clinician opens → sees Evidence Package (risk + drivers + observations + meds)
3. Clinician acts → Accept (create care plan task) / Reject (log rationale) / Modify
4. Action logged → Audit record + Feedback dataset
5. Metrics updated → Concordance, time-to-review, alert fatigue
6. Drift check → If concordance drops → trigger retraining review
```

## Safety Guardrails
- **No Autonomous Action**: System never changes medication or orders tests
- **Abstention by Default**: When in doubt, show "insufficient data" not a guess
- **Human-in-the-Loop**: All alerts require clinician acknowledgment
- **Override Logging**: Every dismissal requires rationale (structured + free text)
- **Emergency Break-Glass**: Emergency access with full audit trail
- **Rate Limiting**: Prevent alert storms, configurable per clinician

## Limitations
- Alert fatigue risk: Requires careful threshold tuning and deduplication
- Clinician workflow integration: Must fit existing EHR workflows
- Liability: Clear disclaimer that system is decision support only
- Generalizability: Guardrails and thresholds may need local calibration
- Real-world evidence: Feedback loop requires sustained clinical adoption

## Related Documents
- Backend implementation: `backend/src/mind_dm/objectives/objective_05_digital_decision_support/`
- API endpoints: `docs/06_API/API_ENDPOINTS.md` (risk, alerts, review queue)
- Frontend pages: `docs/05_FRONTEND/PATIENT_WORKSPACE.md` (Risk Prediction, Early Warnings, Care Plan)
- Security: `docs/02_SYSTEM_ARCHITECTURE/SECURITY_ARCHITECTURE.md`
- Monitoring: `docs/09_DEPLOYMENT/CI_CD_GUIDE.md`