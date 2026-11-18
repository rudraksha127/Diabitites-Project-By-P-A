# MIND-DM: Clinician Decision-Support Workspace & UX Specification (DOC-10)

**Design Standard:** WCAG 2.1 Level AA Accessibility, NHS Digital Service Manual, and ISO 9241-210  
**Target User Persona:** Registered Medical Practitioner (RMP), Endocrinologist, Diabetes Educator  
**Frontend Architecture:** Next.js 14 App Router, React 18, TypeScript 5, Tailwind CSS, Lucide Icons  
**Implementation Modules:** `frontend/src/app/patients/[id]/`, `frontend/src/components/`  

---

## 1. Clinician-in-the-Loop Human Agency Principles

In clinical decision support, user experience is a patient safety control. MIND-DM enforces four inviolable design principles:

```mermaid
flowchart TD
    P1["1. Non-Autonomous Human Agency\n(System never writes prescriptions or alters dosages autonomously)"]
    P2["2. Epistemic Transparency\n(Every risk score displays contributing features, data quality & conformal bounds)"]
    P3["3. Alert Fatigue Mitigation\n(PISA artifact suppression & configurable threshold tiers)"]
    P4["4. Redundant Sensory Encoding\n(Never rely solely on red/green color; use shape, text, and icons)"]

    P1 --> WS["Clinician Workspace\n(8 Integrated Modules)"]
    P2 --> WS
    P3 --> WS
    P4 --> WS
```

1. **Non-Autonomous Authority:** All model outputs are advisory. RMPs retain 100% independent decision-making authority.
2. **Explainability by Default:** No risk probability is displayed without an accompanying SHAP feature attribution card.
3. **Statutory Non-Diagnostic Badge:** Every screen renders a persistent statutory footer:
   
   > *"MIND-DM is an investigational clinical decision support aid, not a diagnostic device (`is_diagnostic: false`). Clinical decisions must be confirmed by a Registered Medical Practitioner."*

---

## 2. The 8-Section Patient Workspace Journey

The clinician workspace (`/patients/[id]`) organizes longitudinal clinical intelligence into 8 dedicated sub-pages:

```mermaid
flowchart LR
    M1["1. Overview\n(/overview)"] --> M2["2. Health Timeline\n(/timeline)"]
    M2 --> M3["3. Medication & Response\n(/medications)"]
    M3 --> M4["4. Risk Prediction\n(/risk)"]
    M4 --> M5["5. Early Warnings\n(/warnings)"]
    M5 --> M6["6. Data Quality\n(/data-quality)"]
    M6 --> M7["7. Complications\n(/complications)"]
    M7 --> M8["8. Care Plan\n(/care-plan)"]
```

### Table 1: Patient Workspace Page Specifications

| Module | Route | Primary Visual Component | Key Clinical Information Displayed | Objective Alignment |
|:---|:---|:---|:---|:---:|
| **1. Overview** | `/patients/[id]/overview` | `OverviewSnapshotCard` | Patient Demographics, Glycemic Summary (TIR, GMI, Mean Glucose), Current Risk Category, Active Regimen | O1–O5 |
| **2. Health Timeline** | `/patients/[id]/timeline` | `MultitrackTimelineChart` | Synchronized time-series tracks: 15-min CGM telemetry, episodic $\text{HbA}_{1\text{c}}$, clinic visits, and hospitalization bars | O1 |
| **3. Medication & Response** | `/patients/[id]/medications`| `AdherenceRing` & `PrePostShift`| Evidence-weighted medication history, PDC adherence gauge, pre/post trajectory inflection curves ($\Delta\text{HbA}_{1\text{c}}$) | O1, O3 |
| **4. Risk Prediction** | `/patients/[id]/risk` | `RiskGauge` & `ConformalCone` | 60-min acute hypoglycemia risk, 30-day readmission probability, 90% conformal confidence interval bounds | O4 |
| **5. Early Warnings** | `/patients/[id]/warnings` | `EarlyWarningFeed` | Timestamped clinical signals, PISA compression artifact flags, and clinician acknowledge/dismiss audit controls | O3–O5 |
| **6. Data Quality** | `/patients/[id]/data-quality`| `DataQualityRing` | Data Quality Index (DQI), missingness mask distribution ($m_t$), sensor noise ratio, and prediction sufficiency badge | O2 |
| **7. Complications** | `/patients/[id]/complications`| `OrganRiskMatrix` | Chronic micro/macrovascular surveillance: eGFR/Nephropathy slope, Retinopathy status, ASCVD risk markers | O4 |
| **8. Care Plan** | `/patients/[id]/care-plan` | `ClinicalActionPlan` | Suggested laboratory follow-ups, lifestyle targets, clinician signature and EHR export gateway | O5 |

---

## 3. SHAP Feature Attribution Cards (`ShapDriversCard.tsx`)

Every risk prediction is paired with a local feature attribution breakdown derived from TreeSHAP values:

```mermaid
flowchart LR
    A["Model Risk Output\nP(Hypoglycemia) = 28.4%"] --> B["ShapDriversCard Component"]
    B --> C["Risk Escalating Drivers (+)\n- High 3-hour Glycemic Volatility (+14.2%)\n- Rapid Negative Slope (-2.1 mg/dL/min) (+8.6%)\n- Prior Hypoglycemic Episode (+5.1%)"]
    B --> D["Protective Mitigating Drivers (-)\n- High Medication Adherence (PDC 94%) (-6.2%)\n- Stable Nocturnal Baseline (-4.1%)"]
```

### Visual Specifications
- **Risk Escalating Factors:** Represented with an upward indicator `▲` in amber/coral (`#D97706` / `#E11D48`), displaying exact percentage contributions.
- **Protective Factors:** Represented with a downward indicator `▼` in teal/slate (`#0D9488`), communicating factors pulling the patient toward stability.

---

## 4. Early Warning Policy & Threshold Tiering

To prevent alert desensitization while ensuring acute safety, early warnings are stratified into three distinct tiers:

| Alert Tier | Visual Badge | Trigger Criteria | Recommended Clinical Action | Clinician Interaction |
|:---|:---:|:---|:---|:---:|
| **Level 3: Critical** | High-Contrast Red (`#DC2626`) | Projected glucose $< 54\text{ mg/dL}$ within 30m OR $P(\text{Hypo}) > 0.40$ with DQI $\ge 0.80$ | Immediate carbohydrate rescue protocol review | Requires explicit digital signature or dismissal rationale |
| **Level 2: Warning** | Amber (`#D97706`) | Sustained nocturnal volatility OR downward trajectory without PISA | Prioritize outpatient review within 48 hours | One-click acknowledgement logged to audit trail |
| **Level 1: Informational**| Blue / Slate (`#2563EB`) | Missing lab panel overdue ($> 90\text{d}$) OR PDC $< 75\%$ | Order routine follow-up $\text{HbA}_{1\text{c}}$ or pharmacy check | Non-intrusive badge in review queue |

---

## 5. Design System Tokens & Accessibility Standards

MIND-DM enforces strict accessibility compliance:
1. **Contrast Ratio:** Text and interactive elements maintain a minimum contrast ratio of **4.5:1** against backgrounds (7:1 for critical alert banners).
2. **Colorblind-Safe Palettes:** Never uses color alone to encode status. Red warnings are accompanied by warning triangle icons `⚠️`, amber by clock icons `🕒`, and green by checkmarks `✓`.
3. **Keyboard Navigation:** Full focus trap management and tab-index support across all modal dialogs, drawers, and patient table rows.
