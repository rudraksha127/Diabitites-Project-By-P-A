# Clinical AI Release and Model Governance

## Intended-use boundary

Current intended use is research-oriented early-warning support for qualified clinical review. Exact intended purpose and classification require specialist regulatory review. Do not market or deploy an unapproved clinical function as a wellness feature to avoid regulation.

## Model lifecycle

1. Approved research question and protocol.
2. Data feasibility and dataset license/access check.
3. Cohort, endpoint, feature availability and split freeze.
4. Baseline and candidate models.
5. Reproducibility, calibration, uncertainty and robustness evaluation.
6. Subgroup and external validation where possible.
7. Independent review and model card.
8. Shadow-mode integration and silent performance monitoring.
9. Clinical workflow/usability and safety evaluation.
10. Human governance and regulatory gate before clinical exposure.
11. Controlled model release, change log and post-release monitoring.

## Release record must include

- intended purpose, user and population;
- supported care setting and contraindicated/unsupported settings;
- dataset lineage, license, cohort and time period;
- endpoint definition and label rules;
- feature availability and leakage protection;
- model architecture, code commit, weights hash, dependencies and environment;
- baseline comparisons, all relevant metrics, confidence intervals and calibration;
- missingness/noise/shift tests and subgroup limitations;
- uncertainty/abstention behavior and thresholds;
- known failure modes and human escalation workflow;
- post-deployment monitoring, rollback trigger and owner;
- approvals and regulatory state.

## Hard safety constraints

- No model selects or modifies medication.
- No score is called a diagnosis.
- No “critical risk” label without clinical validation and an approved protocol.
- Do not produce an alert when data are insufficient or outside the validated scope; emit an explicit qualified/abstain status.
- The clinician is the decision-maker; the user interface must show evidence, limitations and model version.
- Test false positive/negative consequences, false alert burden, lead time, calibration and subgroups.
