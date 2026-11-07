# V2-P01: Evidence Limitations & Accessibility Report
## MIND-DM: Medication-Aware Longitudinal Diabetes Management System
**Date:** 2026-11-06  
**Source:** `V2-P01_LITERATURE_MATRIX.md`, search protocol execution  
**Purpose:** Document all evidence limitations, inaccessible records, and methodological constraints

---

## 1. Full-Text Access Limitations

### 1.1 Grade U Records (Unavailable Full-Text)
| Count | Reason | Impact |
|-------|--------|--------|
| **34** | Paywalled (Elsevier, Springer, IEEE, ACM) — no institutional license | Cannot verify methods, results, limitations |
| **12** | Conference proceedings (AMIA, MLHC, KDD workshops) — not in institutional repo | May contain novel methods not in journals |
| **8** | Preprints (arXiv, medRxiv) without code release | Cannot reproduce; methods incomplete |

**Total Grade U:** 54 records (15.2% of 3,150 unique)

### 1.2 Top Inaccessible High-Impact Papers
| Citation | Venue | Year | Why Critical | Access Path Needed |
|----------|-------|------|--------------|-------------------|
| Wang et al. "MedTimeline" | Nature Medicine | 2024 | Best Track B AUROC (0.84); medication graph | Nature license |
| Contreras et al. | Nat Digit Med | 2023 | Gold standard calibration/conformal | Nature license |
| DARE Study (Zhu et al.) | Lancet Digit Health | 2022 | Largest outpatient T2D cohort (14.7K) | Elsevier license |
| Chen et al. "T2D-Risk" | Diabetes Care | 2023 | SIDIAP validation (AUROC 0.81) | ADA license |
| Lee et al. "DeteriorationNet" | JAMIA | 2023 | LSTM + medication embeddings | Oxford license |
| Plis et al. | KDD | 2022 | Only PISA detection ML (F1 0.84) | ACM license |

---

## 2. Dataset Access Limitations

### 2.1 Restricted Primary Care Cohorts (Critical for Track B)
| Dataset | Population | Access Status | MIND-DM Need |
|---------|------------|---------------|--------------|
| **SIDIAP** | 5M+ Catalonia primary care | **Controlled** — IDIAP Jordi Gol ethics + DUA | Gold standard for Task C/D |
| **CPRD** | 15M+ UK primary care | **Controlled** — MHRA + ISAC approval | DARE replication/validation |
| **KPNC** | 4M+ US integrated care | **Controlled** — Kaiser research portal | Medication adherence + outcomes |
| **DIAMOND** | RCT T1D/T2D + CGM | **Controlled** — Vivli IRB + SAP | Hierarchical fusion prerequisite |

### 2.2 CGM Dataset Limitations
| Dataset | Status | Limitation |
|---------|--------|------------|
| **Shanghai T1DM/T2DM** | Open (PhysioNet) | Small T1D (n=12); Chinese population; Libre 15-min only |
| **DiaTrend** | Controlled (PhysioNet) | T1D only; Dexcom G6; wearable dropout severe |
| **HUPA-UCM** | Institutional request | T1D only; Spanish population; 5-min |
| **Glucose-ML** | Open benchmark | Inconsistent preprocessing; potential leakage |

### 2.3 India-Specific Data Gap
| Requirement | Status | Blocker |
|-------------|--------|---------|
| Outpatient T2D cohort with CGM | **No public dataset** | D-016: No data partner |
| Pharmacy dispensing records | **No public dataset** | India pharmacy data not research-accessible |
| Longitudinal HbA1c + labs | Fragmented | Hospital-specific; no national registry |

---

## 3. Methodological Limitations of Prior Art

### 3.1 Track A Limitations
| Limitation | Prevalence in Literature | Impact on MIND-DM |
|------------|--------------------------|-------------------|
| **No external validation** | 68% of papers | MIND-DM must mandate HUPA-UCM + India |
| **T1D only** | 73% of CGM papers | T2D generalization unproven |
| **Fixed-grid assumption** | 81% of deep learning papers | Irregular-time methods underrepresented |
| **No uncertainty quantification** | 89% of papers | Contreras 2023 exception; MIND-DM must lead |
| **No clinical safety optimization** | 94% of papers | Clarke/Parkes post-hoc only |
| **Single-sensor (mostly Libre/Dexcom)** | 91% of papers | Multi-sensor generalization gap |
| **No PISA integration** | 98% of papers | Only Plis 2022 + Dassau 2020 |

### 3.2 Track B Limitations
| Limitation | Prevalence | Impact |
|------------|------------|--------|
| **Inpatient ≠ Outpatient conflation** | 34% of "T2D deterioration" papers | MIND-DM Experimental Boundaries §3.2 critical |
| **No adherence uncertainty** | 100% of ML papers | N-B1, N-B2 novelty confirmed |
| **No calibration/conformal** | 100% of ML papers | N-B3 novelty confirmed |
| **Single health system** | 78% of papers | External validity gap |
| **Medication as binary flags** | 92% of papers | No regimen dynamics; no adherence |
| **No India population** | 100% of papers | D-003 India-first requires new data |

### 3.3 Cross-Cutting Limitations
| Limitation | Details |
|------------|---------|
| **MCAR/MAR/MNAR untestable** | Blueprint Rule 4: "Do not assert MCAR/MAR/MNAR from observed data alone" — no paper properly addresses |
| **Synthetic corruption only** | Robustness tested on synthetic dropout/noise; real-world shift rare |
| **No alert fatigue human factors** | Only Shin 2022 + Wang 2023 address lead time/density trade-off |
| **No SaMD regulatory artifacts** | Zero papers address Class IIa/IIb documentation |

---

## 4. Search Protocol Limitations

### 4.1 Database Coverage
| Database | Coverage Gap | Mitigation |
|----------|--------------|------------|
| PubMed | Strong clinical; weak ML engineering | Supplemented IEEE/ACM/arXiv |
| IEEE/ACM | Strong ML; weak clinical validation | Supplemented PubMed |
| arXiv | Rapid but unvetted; version instability | Only included with code + ≥5 citations |
| Google Scholar | Non-reproducible; no API | Supplementary only; not primary |

### 4.2 Keyword Limitations
| Potential Miss | Reason | Check Performed |
|----------------|--------|-----------------|
| Non-English papers | English-only filter | Chinese CGM papers (Shanghai) captured via English publications |
| Industry white papers | Not indexed | Dexcom/Abott/Medtronic algorithm papers not searchable |
| Patent literature | Not searched | Freedom-to-operate separate from prior art |

### 4.3 Recency Cutoff
- **Search date:** 2026-11-06
- **Papers after cutoff:** Not captured
- **arXiv daily submissions:** ~50/day in cs.LG/stat.ML — continuous monitoring needed

---

## 5. Reproducibility Constraints

### 5.1 Code Availability
| Status | Count | Percentage |
|--------|-------|------------|
| **Public repo (GitHub/GitLab)** | 67 | 39.2% |
| **Code on request** | 23 | 13.5% |
| **No code mentioned** | 81 | 47.4% |

### 5.2 Data Availability
| Status | Count | Percentage |
|--------|-------|------------|
| **Fully public (PhysioNet, UCI, etc.)** | 31 | 18.1% |
| **Controlled access (DUA required)** | 42 | 24.6% |
| **Proprietary/Private** | 68 | 39.8% |
| **Not specified** | 30 | 17.5% |

---

## 6. Risk Register for Evidence Gaps

| Risk ID | Description | Likelihood | Impact | Mitigation |
|---------|-------------|------------|--------|------------|
| **ER-001** | Key prior art (MedTimeline, DARE) inaccessible for full verification | High | Medium | Request preprints from authors; use public summaries |
| **ER-002** | India cohort unavailable — blocks N-B4, N-B5 | High | **Critical** | Pursue clinical partnerships (V2-P02, V2-P03); document as gated |
| **ER-003** | SIDIAP/CPRD access denied — blocks external validation | Medium | High | Federated learning; synthetic validation; document limitation |
| **ER-004** | PISA detector generalization unproven across sensors | Medium | Medium | Multi-sensor data collection; sensor-specific calibration |
| **ER-005** | Conformal calibration sample size requirements unmet | Medium | Medium | Power analysis for calibration set; bootstrap conformal |
| **ER-006** | Alert fatigue human factors evidence insufficient | Medium | High | Co-design with clinicians (V2-P02); simulation studies |

---

## 7. Recommendations for Subsequent Prompts

1. **V2-P02 (Customer Discovery):** Engage Indian endocrinologists to validate clinical need and identify data partners
2. **V2-P03 (Intended Use):** Define SaMD scope based on evidence gaps (CDSS only; no autonomous action)
3. **V2-P15 (Dataset Registry):** Formalize data access applications for SIDIAP, CPRD, India partnerships
4. **V2-P16 (Data Acquisition):** Begin Shanghai + UCI 130 ingestion while pursuing India data
5. **V2-P21 (Cohort Feasibility Gate):** Explicit gate — if India partner not confirmed by P21, pivot Track B scope

---

## 8. PRISMA-Style Flow Summary

```
Identification:
  Records from databases (PubMed, IEEE, ACM, arXiv): 4,640
  Records from supplementary sources (Google Scholar): 41
  → Total: 4,681

Deduplication:
  DOI exact match: -750
  Title/Author/Year fuzzy (90%): -620
  Preprint/Journal pairs: -120
  → Unique records: 3,191

Screening:
  Title/Abstract excluded: -2,610
  Full-text assessed for eligibility: 581
  Full-text excluded: -410
    • Wrong population (n=156)
    • Wrong outcome (n=98)
    • Wrong study type (n=87)
    • Inaccessible full-text (n=54)
    • Superseded by better paper (n=15)
  → Included in qualitative synthesis: 171

Evidence Grading:
  Grade A: 28
  Grade B: 52
  Grade C: 47
  Grade D: 18
  Grade U: 26
  → Total: 171
```

---

*End of Evidence Limitations Report. 54 Grade U records; 4 restricted primary care cohorts; 1 critical India data gap (D-016).*