# Initial Risk Register

| ID | Risk | Likelihood / impact | Mitigation / trigger |
|---|---|---|---|
| R01 | No accessible longitudinal T2DM dataset linking medication and outcome | High / Critical | P00/P15–P21 data feasibility gate; narrow question or obtain approved partner |
| R02 | Clinical workflow does not create enough value | Medium / High | Customer interviews, observed workflow, clickable prototype and pilot metrics |
| R03 | Claimed novelty overlaps with DARE or related prior art | High / High | Reproducible prior-art map; narrow testable contribution |
| R04 | Medication data do not represent actual ingestion | High / High | Separate event evidence types; never infer consumption |
| R05 | Confounding creates medication-effect overclaim | High / High | Prediction-only language and causal-inference separation |
| R06 | Sparse HbA1c cannot support short-horizon predictions | High / High | Align outcome horizon to data cadence; do not force 24–72h |
| R07 | Missingness encodes care access/documentation bias | High / High | Mechanism stress testing, subgroup/site analysis and abstention |
| R08 | Model fails to add value over tabular baseline | Medium / High | Strong baselines and complexity stop rule |
| R09 | False-alert burden harms workflow | Medium / High | Calibration, threshold evaluation, alert budget and clinician review |
| R10 | Regulatory classification requires additional controls | Medium / Critical | Specialist intended-use assessment before external clinical claims |
| R11 | Patient privacy/security incident | Medium / Critical | Privacy by design, threat model, least privilege, audit, response plan |
| R12 | Wrong-patient identity linkage | Medium / Critical | Source-scoped identifiers, duplicate review, audit and correction path |
| R13 | Clinic integration burden blocks adoption | High / High | CSV/manual workflow first; integrations only with validated demand |
| R14 | Customer acquisition and willingness-to-pay unproven | High / High | Buyer interviews, pilot agreements and pricing experiments |
| R15 | Research and clinical product scope become entangled | Medium / High | Separate research environment, production services and release gates |
| R16 | Legacy drafts conflict or are mistaken as verified | Medium / Medium | Immutable archive, source manifest, decision register and supersession notes |
