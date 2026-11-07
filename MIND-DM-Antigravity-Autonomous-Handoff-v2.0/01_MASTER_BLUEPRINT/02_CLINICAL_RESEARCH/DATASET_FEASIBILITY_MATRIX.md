# Dataset Feasibility Matrix

**Main finding:** none of the public datasets in recovered research materials has been demonstrated to contain all the fields needed for adult-T2DM outpatient medication events + repeated glycaemic outcomes + adequate follow-up. Data feasibility is a blocking gate.

| Dataset/source | Scope | Useful for | Main limitation for primary Track B | Decision |
|---|---|---|---|---|
| SIDIAP (DARE study source) | Large primary-care T2DM longitudinal records; DARE study used >200k over 5 years | Closest target-like cohort/prior art | Restricted access; actual variables and permission unconfirmed | Seek partner/access; do not assume downloadable |
| UCI Diabetes 130-US Hospitals | 101,766 inpatient encounters, 130 hospitals, 1999–2008; medication/lab fields | ETL, coding and readmission prototypes | Encounter data; not continuous outpatient adherence/HbA1c trajectory | Supportive engineering research only |
| MIMIC-IV | Hospital EHR with labs, administrations, vitals and admissions | Hospital methods research | Not dedicated outpatient medication-response cohort; credential/access restrictions | Separate hospital cohort only if justified |
| DiaTrend | 54 T1D, CGM and insulin-pump data | Track A CGM | T1D/insulin-pump focus, not T2D oral-medication follow-up | Track A only |
| OhioT1DM | 12 T1D, CGM/pump and self-reported context | Sequence/methods prototyping | Small cohort, different population | Track A/methods only |
| ShanghaiT2DM | 100 T2D subjects, short 3–14 day CGM periods | CGM patterns/short-window research | Not established as multi-month medication/outcome follow-up | Track A/secondary methods |
| T1D-UOM multimodal | 17 T1D, 12 weeks CGM/insulin/nutrition/activity/sleep | Multimodal ingestion/stress tests | Small n and T1D | Pipeline demonstration only |
| Clinical partner EHR | Potentially repeated labs, medication orders, notes, encounters, dispensing and follow-up | Best fit for Track B | Unknown until data dictionary, access, ethics and sample attrition assessed | Priority partner |
| Synthetic cohort | Simulated longitudinal records | Engineering tests and sensitivity experiments | Not sole external clinical validation | Synthetic only, label clearly |

## Required feasibility checklist
For each source: legal access/licence/DUA/ethics; permitted purpose; patient count and eligible count; T2DM definition; follow-up range; repeated HbA1c/glucose density; medication event types and timestamp accuracy; drug coding/dose/start-stop/switch; adherence origin; outcome and missing follow-up/censoring; source linkage/duplicates; subgroup representation; selection bias; index-time/horizon feasibility without leakage; sample/event count vs model complexity.

## Gate
**GO** if lawful access, patient-level/temporal splits and outcome/medication coverage are feasible.  
**NARROW** if data support a smaller task; rename it and avoid unsupported generalisation.  
**NO-GO for primary model** if event linkage/follow-up or rights are insufficient. Continue workflow software or seek a partner.
