# Clinical and Model Release Gates

| Gate | Required evidence | Permitted state after pass |
|---|---|---|
| G0 Research specification | Research question, population, outcome candidates, evidence register | Discovery |
| G1 Data feasibility | Lawful access, schema, medication coverage, repeated outcomes, follow-up, linkage and missingness report | Cohort and protocol design |
| G2 Protocol freeze | Clinician/statistician-approved endpoint, horizon, splits, metrics and analysis plan | Baseline training |
| G3 Baseline benchmark | Leakage audit, comparable splits, benchmark report, confidence intervals | Candidate research model |
| G4 Incremental value | Medication-aware ablations and repeatable practical gain over strong baseline | Candidate model validation |
| G5 Reliability | Calibration, uncertainty, abstention, stress testing, subgroup and shift analysis | Shadow evaluation |
| G6 Independent validation | External/temporal performance and model card | Controlled workflow study consideration |
| G7 Clinical workflow | Clinician review, human factors, false-alert burden, workflow outcomes and safety case | Controlled pilot consideration |
| G8 Regulatory/privacy approval | Intended-use classification, ethics, privacy, legal and institutional approvals | Only the deployment mode specifically authorized |
| G9 Production readiness | Security, operational SLOs, incident response, backup restore, rollback and support | Restricted production only if separately approved |

A pass at one gate does not automatically pass the next. A model can be rejected at G4 even if it is technically sophisticated. Negative results are legitimate and must be preserved.

No numerical clinical threshold is pre-authorized in this document. Thresholds require endpoint-specific clinical and statistical justification before test evaluation.
