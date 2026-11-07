# MIND-DM Research Protocol — Integrated Baseline

## Research identity
Working title: Medication-Aware Longitudinal Artificial Intelligence for Early Detection of Deteriorating Diabetes Control. Population: adults with T2DM, subject to data feasibility and final protocol. Initial design: retrospective longitudinal predictive-model development/evaluation; independent external validation and prospective evaluation only where feasible and approved. **Proposal/protocol stage; no empirical performance or clinical benefit is claimed.**

## Umbrella research objectives (original 5)
1. Develop AI models that jointly analyse medication usage and longitudinal patient health data to monitor diabetes-related risk.
2. Handle irregular, noisy and patient-generated clinical data.
3. Identify early warning patterns associated with poor response to ongoing diabetes medication.
4. Predict short-term risk escalation associated with sustained glucose instability and adverse clinical trends.
5. Integrate AI-generated risk indicators into a digital system supporting real-time decision awareness.

## Operational research objectives (revised proposal: 7)
1. Characterise longitudinal data: glycaemic measurements, medication records, clinical variables, observation intervals, missingness and limitations.
2. Establish transparent baselines.
3. Evaluate medication-aware temporal modelling and incremental value of initiation, discontinuation, regimen changes, dose records, refill indicators and adherence evidence where available.
4. Examine robustness to missingness, irregular intervals, measurement noise and population differences.
5. Develop interpretable outputs describing risk-associated factors, temporal change, data sufficiency and uncertainty.
6. Validate reliability using discrimination, calibration, lead time, false-alert burden and subgroup performance.
7. Assess research/practical value and decide whether to continue, externally validate, prospectively evaluate or reformulate.

## Primary research question
At a prespecified index time and future horizon, does a time-aware model jointly representing clinical trajectory, observation process, measurement/source reliability and timestamped medication events improve prediction of clinically meaningful future glycaemic deterioration over the strongest appropriate baseline, while retaining calibration and useful warning characteristics under realistic missingness, irregular sampling and noise?

## Research questions
- RQ1: Does longitudinal medication information improve prediction over a clinical-history baseline?
- RQ2: Which temporal medication representations add value on identical splits?
- RQ3: How do irregular intervals, missing measurements and incomplete medication records affect reliability?
- RQ4: Which missing-data strategies maintain performance under plausible incomplete-data patterns?
- RQ5: Can outputs be interpretable/calibrated with useful lead time and acceptable false-alert burden?
- RQ6: How consistent is performance across demographic, clinical, temporal and healthcare-setting subgroups?
- RQ7: Does the framework add measurable value, or can a simpler model perform similarly?

## Provisional hypotheses
H1: timestamped medication information may add value if records are sufficiently informative and complete.  
H2: explicit temporal representation may add information beyond static summaries.  
H3: missingness/irregularity-aware methods may reduce degradation under prespecified data-quality stress.  
H4: calibration, uncertainty and warning thresholds are needed beyond discrimination.  
H5: performance and errors may vary by subgroup/setting, requiring external validation.

These hypotheses can fail. Negative results must be reported.

## Population and design
Adults with T2DM initially, unless a different population is approved. Do not indiscriminately combine T1D/T2D. Define age, diagnostic evidence, minimum follow-up, measurement availability, medication data, exclusions, censoring and duplicates. Use authorised, appropriately de-identified retrospective data first. External validation should use separate site/period/cohort if available. Prospective work requires institutional and ethics approval.

## Candidate outcome/horizon
Candidate primary outcome: clinically meaningful deterioration in glycaemic control in a prespecified future period, potentially clinician-reviewed HbA1c change/threshold or sustained abnormal glucose pattern. The recovered dossier discusses HbA1c rise >=0.5 percentage points over 90–180 days only as a candidate sensitivity definition, **not a clinical rule**. Do not freeze without clinician/statistician and feasibility review. Treatment escalation alone is not deterioration. If dataset cannot support endpoint/horizon, narrow/reformulate before modelling.

Track A CGM has a separate protocol, cohort, target, cadence, horizon, completeness criteria and metrics.

## Candidate model ladder
B0 simple clinical baseline; B1 logistic/linear/survival as suitable; B2 CatBoost/XGBoost/LightGBM; B3 simple imputation + same estimator; B4 GRU-D; B5 selected SAITS/BRITS pipeline only where past-only inference is possible; B6 one irregular-time method (mTAN or Neural CDE) if data support; B7 DARE/closest reproducible T2DM temporal comparator if fair access permits; candidate MIND-DM fusion only after baselines. Avoid model zoo; deep learning is not assumed superior.

## Evaluation
Discrimination: AUROC, AUPRC. Probability quality: Brier, log loss, calibration curve/intercept/slope (Brier is not calibration-only). Threshold: sensitivity, specificity, PPV, NPV. Warning: lead time, event sensitivity at fixed alert burden, false alerts per patient-time, duplicate alert and episode definitions. Utility: decision curve/net benefit where appropriate. Robustness: changes in Brier/AUPRC/calibration across scenarios. Selective prediction: risk-coverage, abstention and error among non-abstained. Subgroups: calibration, sensitivity and burden with sample counts/uncertainty. Efficiency: training/inference, memory and data requirement.

Patient-level separation, temporal holdout and external validation when possible. Train-only preprocessing; tuning/calibration/threshold selection on development/validation, never final test.

## Data-quality stress test
Separate natural missingness from synthetic sensitivity experiments: MCAR masking; MAR-like masking based on observed variables; MNAR sensitivity assumptions (not identification); block gaps; thinning/irregularity; whole-modality removal; measurement noise; timestamp/coding error; temporal/site shift. Use fixed seeds and same masks across models. Report every scenario. Do not call simulated MNAR ground truth.

## Candidate research contribution
A reproducible evaluation of a design combining time-indexed clinical trajectory, observation process, source/measurement quality and medication-event timing with qualified/withheld predictions when data are insufficient. Accept only if verified prior-art review and empirical evidence support it. MIND-DM is a working method label, not a novelty claim.

## Reporting/governance
Use TRIPOD+AI for prediction model reporting, PROBAST+AI for bias/applicability assessment, and DECIDE-AI for early-stage live clinical evaluation where relevant. Follow ICMR AI ethics guidance, institutional review, data-use agreements, de-identification and consent/waiver requirements.
