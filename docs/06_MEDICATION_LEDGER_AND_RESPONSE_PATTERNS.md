# MIND-DM: Medication Ledger & Response Pattern Intelligence (DOC-06)

**Standards:** ISPOR Adherence Measurement Standards, ATC/DDD Guidelines, and WHO Pharmacotherapy Ontology  
**Implementation Modules:** `mind_dm.medications`, `mind_dm.data_engineering.canonical_schemas`  
**Core Deliverables:** Evidence-Weighted Canonical Ledger, Adherence Indices (MPR/PDC), Pre/Post Response Windows  
**Epistemic Constraint:** Observed associations strictly distinguished from counterfactual causal proof  

---

## 1. Canonical Medication Event Taxonomy & Evidence Grading

Traditional Electronic Health Record systems treat all medication entries uniformly. However, a written prescription does not guarantee pharmacy collection, nor does dispensing confirm that the patient swallowed the tablet. MIND-DM introduces an **Evidence-Weighted Medication Hierarchy**:

```mermaid
flowchart TD
    E1["Prescription Issued\n(FHIR MedicationRequest)\nEvidence Grade: PRESCRIBED (0.60)"] --> E2["Pharmacy Dispensation\n(Claims / Dispense Log)\nEvidence Grade: DISPENSED (0.85)"]
    E2 --> E3["Patient Log / Diary\n(App Self-Report)\nEvidence Grade: REPORTED (0.70)"]
    E3 --> E4["Smart Bottle / Connected Pen\n(Sensor Telemetry)\nEvidence Grade: VERIFIED (1.00)"]
    
    N1["Clinical Note Extraction\n(NLP Inferred)\nEvidence Grade: INFERRED (0.40)"] -.-> E1
```

### Table 1: Medication Evidence Hierarchy

| Evidence Grade | Primary Source | Evidential Weight ($w_e$) | Clinical Meaning | Typical Failure Mode |
|:---|:---|:---:|:---|:---|
| **VERIFIED** | Smart pill bottle, smart insulin pen | **1.00** | Confirmed physical ingestion or injection event | Battery depletion, sensor disconnection |
| **DISPENSED** | Pharmacy claims, dispensing database | **0.85** | Medication physically collected by patient | Pill dumped, stored in medicine cabinet unused |
| **REPORTED** | Patient app portal, structured survey | **0.70** | Patient affirms regular medication taking | Social desirability bias, recall inaccuracies |
| **PRESCRIBED** | Physician EHR order, e-prescription | **0.60** | Intended clinical regimen prescribed by doctor | Primary non-adherence (prescription never filled) |
| **INFERRED** | Unstructured clinic progress note | **0.40** | Natural language processing entity extraction | Ambiguous negation, outdated medication mention |

---

## 2. Adherence Quantification: MPR vs PDC

MIND-DM quantifies treatment compliance over longitudinal review windows using two internationally validated pharmacoepidemiological indices:

```mermaid
flowchart LR
    A["Medication Possession Ratio (MPR)"] -->|"Measures Refill Volume\nCan exceed 1.0 (Overfill)"| B["Refill Adherence Index"]
    C["Proportion of Days Covered (PDC)"] -->|"Tracks Daily Coverage\nCapped at 1.00 (Standard)"| D["True Regimen Availability"]
```

### 2.1 Medication Possession Ratio (MPR)
Measures the total days supply of medication obtained relative to the observation interval:

$$\text{MPR} = \frac{\sum_{i=1}^K \text{Days Supply}_i}{\text{Total Days in Evaluation Window}} \times 100\%$$

*Limitation:* Early refills can push $\text{MPR} > 100\%$, masking sporadic compliance gaps.

### 2.2 Proportion of Days Covered (PDC)
The gold standard for multi-drug chronic disease management. Evaluates each calendar day independently:

$$\text{PDC} = \frac{\sum_{d=1}^T \mathbb{I}(\text{Patient has medication available on day } d)}{T} \times 100\%$$

Where $\mathbb{I}(\cdot)$ is the binary indicator function. A patient is clinically classified as **Adherent** if $\text{PDC} \ge 80\%$.

---

## 3. Medication Change Signatures

Whenever a pharmacotherapy change occurs, MIND-DM compiles a structured **Medication Change Signature**:

$$\Sigma_{\text{med}} = \langle \text{PatientID}, t_{\text{event}}, \text{DrugClass}, \text{PreviousDose}, \text{NewDose}, \text{ChangeType}, \text{Confidence} \rangle$$

### Change Types:
1. **Initiation:** Introduction of a new antihyperglycemic drug class (e.g., adding an SGLT2 inhibitor to baseline metformin).
2. **Up-Titration:** Dosage escalation (e.g., Metformin 500mg BID $\to$ 1000mg BID) to address persistent hyperglycemia.
3. **Down-Titration:** Dosage reduction triggered by recurrent hypoglycemia or renal function changes.
4. **Class Switch:** Discontinuation of one class replaced by an alternative (e.g., stopping Sulfonylurea due to hypoglycemia risk, starting GLP-1 RA).
5. **Discontinuation:** Therapy cessation with no replacement.

---

## 4. Pre/Post Trajectory Inflection Windows

To evaluate therapy effectiveness over time, MIND-DM anchors clinical observations around the index change date $t_0$:

```mermaid
gantt
    title Pre- and Post-Medication Change Analysis Windows
    dateFormat X
    axisFormat %d d
    section Windows
    Pre-Intervention Baseline ([-90d, 0]) :a1, 0, 90
    Index Medication Event (t_0)          :milestone, m1, 90, 0
    Washout / Stabilization ([0, +30d])    :a2, 90, 120
    Post-Intervention Evaluation ([+30d, +90d]) :a3, 120, 180
```

### Trajectory Shift Metrics:
- **Glycemic Shift:** $\Delta \text{HbA}_{1\text{c}} = \text{HbA}_{1\text{c}}(\text{Post}) - \text{HbA}_{1\text{c}}(\text{Pre})$
- **Time-in-Range Shift:** $\Delta \text{TIR} = \text{TIR}_{70-180}(\text{Post}) - \text{TIR}_{70-180}(\text{Pre})$
- **Glycemic Variability Shift:** $\Delta \text{CV} = \text{CV}_{\text{glucose}}(\text{Post}) - \text{CV}_{\text{glucose}}(\text{Pre})$

---

## 5. Inviolable Epistemic Guardrail: Non-Causal Attribution

> [!CAUTION]
> **MANDATORY SCIENTIFIC CONSTRAINT:**  
> Observational clinical data inherently suffers from confounding by indication, dietary fluctuations, illness, and concurrent lifestyle alterations. MIND-DM strictly asserts that all reported before/after changes represent **observed temporal associations**, not randomized causal proof. The software UI prohibits phrasing such as *"Drug X caused a 1.2% drop in HbA1c"* and replaces it with *"Following initiation of Drug X, an observed decrease of 1.2% in HbA1c was recorded (PDC: 84%, confounding factors unadjusted)."*
