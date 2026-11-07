# Market & Competitor Research — MIND-DM

**Evidence snapshot:** 4 November 2026. This is a targeted market scan, not a paid market database analysis or complete competitor teardown. Official product pages show vendor positioning, not independent proof of clinical effectiveness.

## 1. Epidemiology is not addressable market
IDF Diabetes Atlas 2025 country data estimates **89,826,900 adults with diabetes in India in 2024** and ~156.7m by 2050. This establishes disease burden only. It does not equal T2DM patients reachable by a clinic platform or customers willing to pay.

Sources: [IDF India country data](https://diabetesatlas.org/data-by-location/country/india/); [IDF Atlas](https://diabetesatlas.org/).

## 2. Indian digital workflow signal
RSSDI–Koita Centre for Digital Diabetology reports its 2024 survey of 350+ RSSDI members: fewer than 40% used Clinic Management Systems and fewer than 10% telemedicine, alongside interest in CGM integration, patient apps, decision support and analytics. Interpretation: there is a digital adoption gap and a potential opportunity, but also training, integration and change-management barriers. This is not a willingness-to-pay study.

Source: [RSSDI–Koita Centre for Digital Diabetology](https://www.koitafoundation.org/KCDD).

## 3. Competitors and substitutes

| Product/category | Publicly described strengths | Implication for MIND-DM |
|---|---|---|
| [Glooko](https://glooko.com/) | Diabetes device data and care-team workflows; verify current India availability/features in a detailed teardown. | Device aggregation and clinical visualisation are established categories. |
| [BeatO](https://www.beatoapp.com/) | Connected glucose monitoring, app analysis, doctor/diabetes support and supplies ecosystem. | Do not compete as a generic consumer/device ecosystem. |
| [Fitterfly](https://www.fitterfly.com/) | Diabetes programmes combining monitoring/CGM, tests, doctors, nutrition, activity and coaching. | Coaching and bundled care is a different business model, not an exact B2B software comparator. |
| [Twin Health](https://www.twinhealth.com/) | Digital Twin/AI positioning, device-connected metabolic insights and human care team/coaching. | Personalised metabolic-care positioning already exists; MIND-DM must prove workflow value. |
| Existing CMS/EHR/spreadsheets/WhatsApp/paper | Incumbent workflows with low switching cost, even when fragmented. | The real substitute may be current manual workflow, not only another AI product. |

Official vendor websites should be rechecked for feature and price changes: Fitterfly, Twin Health, BeatO and Glooko. Never infer absence of medication features or AI capabilities without feature-level evidence.

### Candidate gap — not yet a market fact
MIND-DM may offer value through a **source-aware medication-event + longitudinal glycaemic timeline + data-sufficiency assessment + clinician review workflow** for fragmented outpatient follow-up. Validate this with actual clinicians; do not claim competitors lack it.

## 4. Data feasibility is the critical dependency
- **DiaTrend:** 54 Type 1 diabetes participants with CGM and insulin-pump data; useful for dense CGM methods, not adult T2DM outpatient medication/HbA1c follow-up.
- **OhioT1DM:** 12 Type 1 participants with CGM/pump and self-reported context; small, different population.
- **ShanghaiT2DM:** 100 T2D subjects, short 3–14 day CGM periods; not established as a multi-month regimen/outcome cohort.
- **UCI Diabetes 130-US Hospitals:** 101,766 inpatient encounters, medication and lab fields; useful for pipeline prototype, not an outpatient adherence/HbA1c follow-up dataset.
- **MIMIC-IV:** hospital EHR with medications administered, labs and vital data; not a dedicated outpatient longitudinal medication-response cohort.
- **SIDIAP/primary care records:** closer to target T2DM longitudinal question, but access is restricted and must be negotiated.

**Conclusion:** the primary Track B research question cannot be assumed answerable with a freely downloadable dataset. Secure a clinical partner or narrow the research question. Track A CGM remains separate.

Starting points: [UCI](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008), [MIMIC-IV](https://physionet.org/content/mimiciv/), [DiaTrend](https://github.com/IrinaStatsLab/DiaTrend), [OhioT1DM](https://smarthealth.cs.ohio.edu/OhioT1DM-dataset.html), [SIDIAP](https://www.sidiap.org/).

## 5. Market sizing — bottom-up only
- Define ICP: diabetes/endocrinology clinics or hospital departments with recurring follow-up, material record fragmentation and an identifiable budget holder.
- Build verified site list by geography and type.
- Interview buyer and daily users; document procurement, existing software, budget, integration/support costs.
- Test per-active-patient, per-clinician/site and paid-pilot pricing structures.
- Size serviceable revenue from verified reachable sites × observed annual contract value; show sensitivity and uncertainty.

Do not transfer Fitterfly/Twin consumer managed-care package prices into a clinic SaaS model.

## 6. Customer discovery plan
Proposed first cohort (not statistically representative):
- 8–12 diabetologists/endocrinologists/RMPs.
- 3–5 clinic owners/admins/procurement stakeholders.
- 3–5 coordinators/medical-record/operations staff.
- 4–6 patients only if patient experience is in scope and privacy/ethics safeguards exist.

Ask about current workflow, source-of-truth, time to reconstruct timeline, medication changes, adherence evidence, correction burden, clinical responsibility, alert fatigue, integration barriers, pilot willingness, budget owner and payment trigger. Observe pre-visit preparation time and correction burden where permitted. Do not collect identifiable patient data during sales discovery.

## 7. Market survival threats

| Threat | Mitigation / gate |
|---|---|
| No distinct workflow pain | Workflow observation and design partners before large build. |
| No longitudinal T2DM dataset | Clinical partner, data feasibility gate, narrow or stop AI workstream. |
| Double-entry burden | Import/integration, provenance, measure staff effort. |
| Regulatory uncertainty | Early intended-use review with qualified counsel. |
| CGM cost/access barrier | Make CGM optional, not a core prerequisite. |
| No model uplift | Strong baselines; simplify if equivalent. |
| Alert fatigue | Calibration, persistence, abstention and shadow mode. |
| Integration fragmentation | Canonical model and adapters; FHIR only when justified. |
| Privacy breach | Minimisation, consent, least privilege, encryption and audit. |

## 8. Market decision
**Conditional GO** for clinician-first workflow validation. Not yet a GO for broad consumer acquisition or live clinical prediction. Commercial viability remains unproven until clinics use the product repeatedly and a buyer commits to payment/renewal.
