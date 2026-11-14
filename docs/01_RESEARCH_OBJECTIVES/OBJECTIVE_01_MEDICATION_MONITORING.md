# Objective 01: Medication Monitoring

## Research Question
**How can medication usage and long-term patient health data be analysed together?**

## Overview
This objective builds the foundation for medication-aware diabetes management by creating a canonical medication ledger that captures the full lifecycle of medication events with evidence grading.

## Problem Statement
Current clinical systems treat all medication records equally. A prescription, a pharmacy dispensing record, a patient's self-report, and a verified ingestion event (e.g., smart pill bottle) carry vastly different evidentiary weight. MIND-DM distinguishes these to enable reliable longitudinal analysis.

## Inputs
| Source | Type | Evidence Grade |
|--------|------|----------------|
| EHR Prescriptions | Structured (FHIR MedicationRequest) | PRESCRIBED |
| Pharmacy Dispensing | Structured (claims, dispensing records) | DISPENSED |
| Patient Reports | Unstructured/Semi-structured | REPORTED |
| Device Logs | Sensor data (smart bottles, inhalers) | VERIFIED |
| Clinical Notes | NLP-extracted | INFERRED |

## Processing Pipeline

### 1. Ingestion (`ingestion/`)
- Normalize heterogeneous sources to canonical `MedicationEvent` schema
- Extract: medication (ATC code, generic name, brand), dose, route, frequency, start/end dates
- Assign evidence grade based on source
- Validate against medication reference data (`mind_dm.medications`)

### 2. Medication Ledger (`medication_ledger/`)
- Build patient-level timeline of medication events
- Handle overlapping prescriptions, dose changes, switches, discontinuations
- Compute active medication periods with evidence-weighted confidence
- Track medication class changes (e.g., metformin → metformin + SGLT2i)

### 3. Adherence Analysis (`adherence/`)
- **MPR (Medication Possession Ratio)**: Days supplied / days in period
- **PDC (Proportion of Days Covered)**: Proportion of days with medication available
- **Gap Analysis**: Identify and characterize gaps > threshold days
- **Persistence**: Time to discontinuation
- Evidence-weighted adherence (DISPENSED > PRESCRIBED > REPORTED)

### 4. Longitudinal Tracking (`longitudinal_tracking/`)
- Medication change events: initiation, dose up/down titration, switch, add-on, discontinuation
- Link changes to clinical context (HbA1c, glucose trends, adverse events)
- Generate "medication change signatures" for response analysis (Objective 03)

## Outputs
| Artifact | Description | Consumers |
|----------|-------------|-----------|
| `MedicationEvent[]` | Canonical events with evidence grades | O2, O3, O4, O5 |
| `MedicationLedger` | Patient timeline with active periods | O3, O5 |
| `AdherenceReport` | MPR, PDC, gaps, persistence per medication | O3, O4 |
| `MedicationChangeEvent[]` | Structured change events with context | O3, O4 |

## Key Data Structures

```python
# Canonical medication event
class MedicationEvent:
    patient_id: str
    event_id: str
    medication: MedicationReference  # ATC, generic, strength, form
    dose: Quantity
    route: Route
    frequency: Frequency
    start_date: datetime
    end_date: Optional[datetime]
    evidence_grade: EvidenceGrade  # PRESCRIBED | DISPENSED | REPORTED | VERIFIED | INFERRED
    source_system: str
    provenance: ProvenanceRecord

# Evidence grades (hierarchical)
class EvidenceGrade(Enum):
    VERIFIED = 5    # Direct observation (smart device, observed dosing)
    DISPENSED = 4   # Pharmacy dispensing record
    PRESCRIBED = 3  # Clinician prescription
    REPORTED = 2    # Patient self-report
    INFERRED = 1    # NLP from clinical notes
```

## Shared Modules Used
- `mind_dm.medications` - ATC hierarchy, drug interactions, standard dose ranges
- `mind_dm.data.ingestion` - Base adapters, validation pipelines
- `mind_dm.clinical` - Patient context, clinical data structures
- `mind_dm.data_engineering.temporal` - Irregular time alignment

## Integration Points
- **→ Objective 02**: Medication events as temporal anchors for data quality assessment
- **→ Objective 03**: Medication change events trigger response analysis windows
- **→ Objective 04**: Active medications and adherence as risk model features
- **→ Objective 05**: Medication ledger displayed in patient workspace

## Validation
- Synthetic medication trajectories with known ground truth
- Comparison against pharmacy claims gold standard (where available)
- Clinician review of generated ledgers for face validity

## Limitations
- Evidence grading requires source system metadata not always available
- Patient-reported adherence subject to recall bias
- OTC medications and supplements often missing from structured data
- Cross-system deduplication challenging without unique identifiers

## Related Documents
- Backend implementation: `backend/src/mind_dm/objectives/objective_01_medication_monitoring/`
- API endpoints: `docs/06_API/API_ENDPOINTS.md` (medication ledger routes)
- Frontend display: `docs/05_FRONTEND/PATIENT_WORKSPACE.md` (Medication & Response page)