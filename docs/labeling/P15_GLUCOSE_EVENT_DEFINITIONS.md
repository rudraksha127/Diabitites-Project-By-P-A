# MIND-DM — Prompt 15: Clinical Glucose Event Definitions & Categorization Standards

## 1. Clinical Grounding & Authoritative Guidelines

All glucose event definitions, thresholds, and temporal classifications in MIND-DM are strictly aligned with international clinical standards:
1. **American Diabetes Association (ADA) Standards of Care in Diabetes (2026)**, *Section 6: Glycemic Goals, Hypoglycemia, and Hyperglycemic Crises*.
2. **International Consensus on Time in Range (2019)** (*Diabetes Care 2019;42(8):1593–1603*).
3. **ISO 15197:2013/2015**: Requirements for in vitro blood-glucose monitoring systems.

---

## 2. Hypoglycemia Classification Hierarchy

```mermaid
flowchart TD
    G["Continuous Glucose Reading (G)"] --> Check{"Glycemic Threshold"}
    Check -- "G >= 70 mg/dL" --> Norm["Normoglycemia / Target Range"]
    Check -- "54 <= G < 70 mg/dL" --> L1["Level 1 Hypoglycemia (Alert Value)"]
    Check -- "G < 54 mg/dL" --> L2["Level 2 Hypoglycemia (Clinically Significant)"]
    
    L3["Level 3 Hypoglycemia (Severe Event)"] -.-> Note["Requires Third-Party Assistance Log (BLOCKED on CGM alone)"]
```

### Exact ADA 2026 Threshold Definitions:
- **Level 1 Hypoglycemia (Hypoglycemia Alert Value)**:
  $$54.0\,\text{mg/dL} \le G < 70.0\,\text{mg/dL}$$
  - *Clinical Rationale*: Sufficiently low to alert the patient of pending neuroglycopenia; triggers carbohydrate ingestion.
  - *Boundary Rule*: Exactly 70.0 mg/dL is classified as normoglycemia; 69.9 mg/dL is Level 1.
- **Level 2 Hypoglycemia (Clinically Significant Hypoglycemia)**:
  $$G < 54.0\,\text{mg/dL}$$
  - *Clinical Rationale*: Threshold at which neuroglycopenic symptoms begin and cognitive function deteriorates. Requires immediate clinical correction.
  - *Boundary Rule*: Exactly 54.0 mg/dL is Level 1; 53.9 mg/dL is Level 2.
- **Level 3 Hypoglycemia (Severe Hypoglycemia)**:
  - *Clinical Rationale*: Characterized by severe cognitive impairment, seizure, coma, or physical incapacitation requiring external assistance.
  - *Status in MIND-DM*: **`BLOCKED`**. Glucose concentration alone does not establish Level 3; clinical documentation of third-party intervention is required.

---

## 3. Hyperglycemia Classification Hierarchy

### Exact Threshold Definitions:
- **Target Range**:
  $$70.0\,\text{mg/dL} \le G \le 180.0\,\text{mg/dL}$$
- **Level 1 Above Range (Postprandial Hyperglycemia)**:
  $$G > 180.0\,\text{mg/dL}$$
  - *Clinical Rationale*: Exceeds the renal threshold of glucose resorption (~180 mg/dL), leading to glucosuria and elevated vascular stress.
- **Level 2 Markedly Elevated (Severe Hyperglycemia)**:
  $$G > 250.0\,\text{mg/dL}$$
  - *Clinical Rationale*: Associated with metabolic decompensation, osmotic diuresis, and elevated risk of diabetic ketoacidosis (DKA) or hyperosmolar hyperglycemic state (HHS).

---

## 4. Single-Observation vs. Sustained-Episode Formulations

To satisfy clinical research standards, two distinct target formulations are evaluated and kept strictly separate:

1. **Single-Observation Detection**:
   $$\text{Event}_{\text{single}} = \mathbb{I}\left( \exists t_i \in (t_0, t_0 + H] \;\text{such that}\; G(t_i) \text{ breaches threshold} \right)$$
   - Captures acute early-warning transients and rapid excursions.

2. **Prespecified Sustained-Episode Detection**:
   $$\text{Event}_{\text{sustained}} = \mathbb{I}\left( \exists t_i, t_{i+1} \in (t_0, t_0 + H] \;\text{such that}\; G(t_i), G(t_{i+1}) \text{ breach threshold and } \Delta t \le 20\,\text{min} \right)$$
   - Filters out isolated sensor noise spikes or single measurement anomalies, identifying persistent physiological episodes ($\ge 30$ minutes duration).

---

## 5. Signal Quality & Nocturnal Sensor Compression Conditioning

Pressure-Induced Sensor Attenuation (PISA) occurs during nocturnal sleep when a patient lies directly on the sensor, temporarily reducing interstitial fluid flow and inducing artificial hypoglycemic plunges.

- **Non-Mutative Conditioning Policy**: Suspected PISA readings are **never deleted or replaced**.
- **Model Integration**: Each window provides the composite signal quality weight ($Q \in [0, 1]$) and `is_pisa_artefact` flag from the P13 intelligence engine, allowing downstream loss functions to appropriately downweight low-confidence nocturnal excursions.
