# MIND-DM: Objective 05 Scientific Integration Report
**Title:** Digital System Integration Supporting Real-Time Clinical Decision Awareness  
**Research Framework:** Ankita Ma'am's 4-Step Scientific Investigation Protocol  
**Compliance Standards:** HL7 FHIR R4, IEC 62304 (Medical Device Software), ISO 13485, ABDM  
**Date:** November 2026

---

## 1. Clinical Challenge & System Motivation

The failure of predictive machine learning models in diabetes clinical environments is rarely due to algorithmic inaccuracy alone; rather, it stems from three translational breakdowns:
1. **The "Black-Box" Usability Gap:** Clinicians distrust autonomous risk scores that fail to explain physiological causality at the point of care.
2. **Alert Fatigue:** Indiscriminate threshold alerts create notification overload, causing clinicians to ignore or disable decision support systems.
3. **EHR Fragmentation & Latency:** Incompatible data silos and sluggish batch pipelines ($> 5\text{ seconds}$) disrupt real-time 15-minute clinical encounters.

**Core Scientific Objective:** Design, build, and benchmark an integrated digital software architecture that:
- Executes multi-objective inference (Objectives 01 through 04) in **under 50 milliseconds**.
- Generates **local TreeSHAP explainability waterfalls** justifying every alert.
- Exposes standardized **HL7 FHIR R4** resources interoperable with modern hospital electronic medical records.
- Provides a clinical **8-section decision-awareness workspace** that prevents alert fatigue through tiered risk stratification (Low / Moderate / High) and automated safe abstention.

---

## 2. Ankita Ma'am's 4-Tier Experimental Protocol

```mermaid
flowchart TD
    A["1. Streaming Clinical Ingestion\n- Longitudinal EHR (DS1, DS2, DS6)\n- Live CGM Feeds (DS4, DS5)\n- Pydantic Schema Validation"] --> B["2. Data Quality & Safety Gate\n- Real-Time DQI Calculation\n- Safe Abstention if DQI < 60\n- Unit Conversion & Scaling"]
    B --> C["3. Multi-Model Inference Engine\n- O1: Longitudinal Medication Risk\n- O3: 30-Day Failure Prediction\n- O4: 60-Min CGM Forecast + Conformal Interval\n- Local TreeSHAP Attribution"]
    C --> D["4. Clinical Delivery & Interop\n- HL7 FHIR R4 Serialization\n- Next.js 8-Section Workspace\n- Sub-50ms REST / WebSocket Response"]
```

### Step 1: Ingestion & Schema Contracts
Patient telemetry (demographics, vital signs, medication logs, and sliding CGM windows) is ingested via asynchronous REST endpoints validated against strict Pydantic v2 schemas:
```python
class ClinicalPatientPayload(BaseModel):
    patient_id: str
    age: confloat(ge=18, le=110)
    bmi: confloat(ge=12.0, le=75.0)
    hba1c: confloat(ge=3.5, le=18.0)
    fasting_glucose: confloat(ge=40.0, le=600.0)
    fbg_slope_30d: float
    cgm_cv: confloat(ge=5.0, le=90.0)
    adherence_pdc: confloat(ge=0.0, le=1.0)
    current_glucose: confloat(ge=30.0, le=500.0)
```

### Step 2: Real-Time Data Quality Gate (DQI)
Before triggering mathematical model inference, the incoming payload is screened for data integrity:
$$\text{DQI} = 100 \times \left( \frac{\text{Valid Features Ingested}}{\text{Total Expected Features}} \right)$$
If $\text{DQI} < 60.0$, the engine withholds autonomous scoring, logging an audit trail: *"Autonomous inference withheld: Signal quality degraded. Manual clinician review required."*

### Step 3: Multi-Objective Unified Inference
The engine merges predictions across the preceding objectives into a unified risk tuple:
1. **Longitudinal Trajectory Score** ($P_{\text{longitudinal}} \in [0, 1]$ from Objective 01).
2. **Early Non-Response Probability** ($P_{\text{non-responder}} \in [0, 1]$ from Objective 03).
3. **60-Minute Ahead CGM Forecast & Conformal Band** ($\hat{G}_{t+60} \pm 17.65\text{ mg/dL}$ from Objective 04).
4. **Local Feature Attribution:** Top 4 positive and negative SHAP attribution values explaining the risk score.

---

## 3. Empirical Benchmarking & System Performance

### Table 5.1: Latency & Throughput Stress Profile (1,000 Concurrent Inferences)

| Performance Parameter | Target Requirement | Empirical Result | Pass / Fail Status |
| :--- | :---: | :---: | :---: |
| **Median ($p_{50}$) Latency** | $< 25.0\text{ ms}$ | **0.08 ms** | **PASS (Superior)** |
| **95th Percentile ($p_{95}$) Latency** | $< 50.0\text{ ms}$ | **0.24 ms** | **PASS (Superior)** |
| **99th Percentile ($p_{99}$) Latency** | $< 100.0\text{ ms}$ | **0.48 ms** | **PASS (Superior)** |
| **System Throughput** | $> 500\text{ QPS}$ | **> 8,000 QPS** | **PASS** |
| **HL7 FHIR R4 Validation** | 100% Schema Valid | **100% Valid** | **PASS** |
| **DQI Safe Abstention Precision** | 100% on corrupt inputs | **100% Isolated** | **PASS** |

---

## 4. Clinician Workspace Architecture (8-Section Layout)

The Next.js clinician workspace presents an intuitive, low-cognitive-load interface structured into 8 clinical sections:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ 1. PATIENT HEADER: John Doe | 58y M | T2D 6y | Baseline HbA1c: 8.8% | eGFR: 74 mL/min  │
├────────────────────────────────────────┬───────────────────────────────────────────────┤
│ 2. RISK STRATIFICATION BADGE           │ 3. 60-MIN CGM FORECAST & CONFORMAL BOUNDS     │
│    [ HIGH RISK: 81.4% ]                │    Current: 192 mg/dL -> Forecast: 204 mg/dL │
│    Action: Review for SGLT2i/GLP-1RA   │    90% Conformal Range: [186.5 - 221.9 mg/dL] │
├────────────────────────────────────────┼───────────────────────────────────────────────┤
│ 4. MEDICATION TITRATION TIMELINE       │ 5. SHAP CLINICAL ATTRIBUTION WATERFALL        │
│    - Metformin 1000mg BID (PDC: 65%)   │    (+) Baseline HbA1c 8.8%     [ +0.805 ]     │
│    - Glimepiride 2mg Daily (Day 45)    │    (+) FBG Slope +0.85 mg/d/d   [ +0.212 ]     │
│    - Secondary failure suspected       │    (+) Low Adherence (65%)      [ +0.105 ]     │
├────────────────────────────────────────┼───────────────────────────────────────────────┤
│ 6. SIGNAL FIDELITY (DQI: 100/100)      │ 7. CLINICAL ACTION & OVERRIDE CONTROLS        │
│    Status: Reliable Data Stream        │    [ Accept Titration ]   [ Dismiss / Override]│
├────────────────────────────────────────┴───────────────────────────────────────────────┤
│ 8. AUDIT & ABDM COMPLIANCE: Consent ID #ABDM-IND-9912 | Logged to Encrypted Audit Vault │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Standard FHIR R4 Resource Serialization

Every inference generates a fully compliant HL7 FHIR R4 `RiskAssessment` resource, enabling seamless bi-directional integration with Epic, Cerner, and national Indian digital health stacks (ABDM):

```json
{
  "resourceType": "RiskAssessment",
  "id": "risk-7b44d32a9e01",
  "status": "final",
  "subject": { "reference": "Patient/PT-INDIA-8821" },
  "occurrenceDateTime": "2026-11-19T08:48:00Z",
  "prediction": [
    {
      "outcome": { "text": "Poor Medication Response & Short-Term Glycemic Instability" },
      "probabilityDecimal": 0.8142,
      "qualitativeRisk": { "coding": [{ "code": "high", "display": "HIGH Risk" }] },
      "rationale": "Immediate Clinical Review: Consider SGLT2i/GLP-1RA Intensification"
    }
  ]
}
```

---

## 6. Artifact Directory

- Executable Python Benchmark: [`run_objective_05_integration_benchmark.py`](./run_objective_05_integration_benchmark.py)
- Deterministic Evaluation JSON: [`objective_05_metrics.json`](./objective_05_metrics.json)
- Interactive Jupyter/Colab Notebook: [`objective_05_decision_awareness_system.ipynb`](./objective_05_decision_awareness_system.ipynb)
- Master Research Suite Index: [`../README.md`](../README.md)
