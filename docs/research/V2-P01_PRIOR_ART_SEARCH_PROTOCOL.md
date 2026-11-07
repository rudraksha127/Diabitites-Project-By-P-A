# V2-P01: Prior Art Search Protocol
## MIND-DM: Medication-Aware Longitudinal Diabetes Management System
**Date:** 2026-11-06  
**Phase:** Discovery  
**Execution Mode:** One prompt only; stop at acceptance gate.

---

## 1. Search Protocol Overview

### 1.1 Objective
Extend the rapid scoping review established in P01 (RQ1–RQ7, Tasks A–E) into a **reproducible, transparent prior-art search** that:
- Identifies primary literature for each research question
- Maps closest existing models to MIND-DM's Tasks A–E
- Quantifies novelty gaps with confidence intervals
- Documents evidence limitations (inaccessible full-text, preprints, conference abstracts)
- Produces revised research questions if warranted by evidence

### 1.2 Scope Boundaries (Per P01 Experimental Boundaries)
- **Track A (CGM Time-Series):** 5-min glucose forecasting, hypo/hyper event detection, sensor artefact discrimination (PISA), irregular sampling, conformal uncertainty
- **Track B (Longitudinal EHR):** Outpatient T2DM HbA1c deterioration, medication regimen modeling, prescription ≠ ingestion, multi-year complication risk
- **Cross-Cutting:** Missingness mechanisms (MCAR/MAR/MNAR), calibration (ECE, Brier, conformal), alert fatigue, explainability

### 1.3 Explicit Exclusions (Per P01 Decision Log)
- Autonomous insulin delivery / artificial pancreas systems (SDR-003)
- Inpatient-to-outpatient transfer models (SDR-001, Experimental Boundaries §3.2)
- Synthetic patient stitching across datasets (Experimental Boundaries §4)
- Universal 98% accuracy claims (SDR-002)

---

## 2. Search Methodology

### 2.1 Databases & Sources
| Database | Coverage | Access | Query Date |
|----------|----------|--------|------------|
| PubMed/MEDLINE | Biomedical, clinical | Open | 2026-11-06 |
| IEEE Xplore | Engineering, ML, signal processing | Open/Institutional | 2026-11-06 |
| ACM Digital Library | CS, ML, HCI | Open/Institutional | 2026-11-06 |
| arXiv (cs.LG, stat.ML, eess.SP) | Preprints, rapid dissemination | Open | 2026-11-06 |
| Google Scholar (supplementary) | Broad coverage, citation chains | Open | 2026-11-06 |

### 2.2 Search Strings (Per Research Question)

#### RQ1: Missingness & Irregularity Representation
```
Track A (CGM):
  ("continuous glucose monitoring" OR CGM) AND 
  ("missing data" OR "irregular sampling" OR "irregular time series" OR "time-aware" OR "continuous-time" OR GRU-D OR "neural ODE" OR "ODE-RNN" OR "CT-RNN") AND
  (forecasting OR prediction OR imputation)

Track B (EHR):
  ("electronic health record" OR EHR) AND
  ("irregular" OR "missing" OR "informative missingness" OR "visit intensity" OR "encounter frequency") AND
  (diabetes OR "type 2" OR HbA1c) AND
  (prediction OR deterioration OR trajectory)
```

#### RQ2: Noise & Artefact Discrimination (CGM)
```
("continuous glucose monitoring" OR CGM) AND
("artefact" OR "artifact" OR "noise" OR "PISA" OR "pressure-induced" OR "compression" OR "signal quality") AND
("detection" OR "classification" OR "filtering" OR "discrimination")
```

#### RQ3: Benchmarking under Quality Heterogeneity
```
("glucose forecasting" OR "glucose prediction" OR "CGM prediction") AND
("benchmark" OR "comparison" OR "baseline" OR "robustness") AND
("missing" OR "noise" OR "quality" OR "degraded")
```

#### RQ4: Time/Missingness-Aware Architecture Value
```
("time-aware" OR "irregular time" OR "continuous-time" OR "Time2Vec" OR "CT-RNN" OR "GRU-D" OR "ODE-RNN" OR "MTAN") AND
("glucose" OR "CGM" OR "diabetes") AND
("imputation" OR "forecasting" OR "prediction")
```

#### RQ5: Medication History Incremental Value (T2D)
```
("type 2 diabetes" OR T2DM) AND
("medication" OR "drug" OR "pharmacotherapy" OR "treatment" OR "regimen") AND
("HbA1c" OR "glycemic" OR "deterioration" OR "progression") AND
("prediction" OR "risk" OR "model") AND
("incremental" OR "added value" OR "improvement")
```

#### RQ6: Uncertainty Quantification & Calibration Shift
```
("conformal prediction" OR "calibration" OR "uncertainty quantification" OR "Brier score" OR "ECE" OR "expected calibration error" OR "selective prediction" OR "abstention") AND
("diabetes" OR "glucose" OR "CGM" OR "clinical" OR "healthcare")
```

#### RQ7: Actionable Early Warnings & Alert Burden
```
("early warning" OR "alert" OR "alarm" OR "notification") AND
("hypoglycemia" OR "hyperglycemia" OR "glucose" OR "diabetes") AND
("lead time" OR "alert fatigue" OR "false alarm" OR "burden" OR "density")
```

### 2.3 Inclusion/Exclusion Criteria

| Criterion | Include | Exclude |
|-----------|---------|---------|
| **Publication date** | 2018–2026 (recent 8 years) | Before 2018 (unless seminal) |
| **Study type** | Primary research, systematic reviews, benchmarking studies | Editorials, opinions, non-peer-reviewed (except arXiv preprints with code) |
| **Population** | T1D, T2D, mixed diabetes cohorts | Animal models, non-diabetes (unless method transfer) |
| **Outcome** | Glucose forecasting, HbA1c deterioration, event detection, calibration | General ML methods without diabetes application |
| **Data** | CGM, EHR, registry, trial data | Synthetic data only (unless method paper) |
| **Language** | English | Non-English |

### 2.4 Deduplication Strategy
1. Export all results to reference manager (Zotero/CSV)
2. Deduplicate by DOI → Title/Author/Year fuzzy match
3. Flag preprint/journal version pairs (keep journal version if available)
4. Record deduplication log with counts at each stage

### 2.5 Screening Process
- **Title/Abstract screen:** 2 reviewers (simulated via structured criteria)
- **Full-text screen:** For inclusion in literature matrix
- **Conflict resolution:** Document disagreements and resolution

---

## 3. Evidence Grading Framework

| Grade | Definition | Confidence |
|-------|------------|------------|
| **A** | High-quality RCT, prospective validation, external test set, n≥500 | High |
| **B** | Retrospective cohort with temporal split, n≥100, peer-reviewed | Medium-High |
| **C** | Single-center retrospective, internal CV only, n<100 | Medium |
| **D** | Conference abstract, preprint without code, small n | Low |
| **U** | Unavailable full-text (paywalled, no institutional access) | Unknown |

---

## 4. Output Deliverables

| File | Description |
|------|-------------|
| `V2-P01_LITERATURE_MATRIX.md` | Deduplicated matrix: Citation, RQ alignment, Population, Data, Methods, Key Results, Evidence Grade, Limitations |
| `V2-P01_CLOSEST_MODEL_COMPARISON.md` | Side-by-side comparison of closest models to MIND-DM Tasks A–E |
| `V2-P01_NOVELTY_REGISTER.md` | Novelty claims with confidence (High/Medium/Low) and evidence gaps |
| `V2-P01_EVIDENCE_LIMITATIONS.md` | Inaccessible records, preprints, methodological gaps |
| `V2-P01_REVISED_RESEARCH_QUESTIONS.md` | Updated RQs if warranted by evidence |

---

## 5. Traceability & Audit

- All searches logged with exact query strings, dates, result counts
- Screening decisions recorded with rationale
- PRISMA-style flow diagram generated
- Decision register updated (D-015 Algorithm Novelty)

---

## 6. Safety & Ethics
- No PHI accessed or processed
- No proprietary data used
- All sources publicly available or institutional access
- Negative results documented equally

---

*End of Search Protocol. Proceeding to execution.*