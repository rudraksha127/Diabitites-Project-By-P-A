# References and External Evidence Register

**Evidence cut-off for the recovered research dossier:** 26 October 2026.  
**This package refreshes selected market/regulatory checks as of 4 November 2026.** This is not a PRISMA-compliant systematic review. The literature dossier is a critical rapid scoping review and must be expanded and reproduced before a novelty claim or publication submission.

## Evidence categories

### Epidemiology and Indian market context
- International Diabetes Federation, Diabetes Atlas, 11th edition / 2025 updates. India estimate: approximately 89.8 million adults with diabetes in 2024 and a projected 156.7 million by 2050. These are population estimates, not an addressable market, a clinic-buyer count or willingness-to-pay evidence.
- RSSDI–Koita Centre for Digital Diabetology, 2024 technology adoption survey (350+ respondents reported in public material): fewer than 40% used clinic-management systems and fewer than 10% telemedicine. Interpret as a signal of uneven adoption and potential implementation friction, not proof of demand or price.

### Product/competitor evidence
- Glooko: device-data aggregation and clinician workflows; confirm product/region-specific details during the next competitor audit.
- BeatO, Fitterfly, Sugar.fit and Twin Health: Indian digital diabetes management/connected-care examples. Their managed-care programme prices, where publicly displayed, are not directly comparable with B2B clinic SaaS pricing.
- Competitor vendor pages establish marketed features, not independent clinical efficacy.
- Current alternatives to investigate: EMR/CMS, laboratory portals, spreadsheets, WhatsApp, paper records, manual pre-visit review and in-house clinic workflows.

### Technical and methodological prior art
- DARE: longitudinal T2DM Transformer modelling on large primary-care records. The research dossier reports a five-year SIDIAP dataset with >200,000 people and strong cross-validated AUCs for several outcome tasks. Review full paper, code, exact cohort, labels, and validation before making any comparative claim.
- GRU-D: missingness masks and elapsed-time decay in clinical sequence modelling.
- BRITS and SAITS: learned time-series imputation approaches; some implementations use bidirectional context and may not be appropriate for online real-time prediction.
- mTAN and Neural Controlled Differential Equations: irregular-time temporal modelling alternatives.
- Toye et al. (2025) missing-data benchmark: simple interpolation performed strongly in tested settings; not universal evidence that interpolation is best for sparse HbA1c/EHR tasks.
- TRIPOD+AI (2024): reporting guidance for prediction-model studies using regression or machine learning.
- PROBAST+AI: risk-of-bias/applicability assessment framework; check its current official publication status/version before protocol freeze.
- DECIDE-AI: early-stage clinical evaluation reporting guidance for AI decision-support systems.

### Data assets from previous work
- DiaTrend: 54 T1D participants with CGM and insulin-pump data; Track A research only.
- OhioT1DM: small T1D CGM/pump/self-report cohort; Track A research only.
- ShanghaiT2DM: short CGM recording windows for T2D; does not by itself supply broad longitudinal medication-response/outcome linkage.
- UCI Diabetes 130-US Hospitals: historical inpatient encounter data, not continuous outpatient longitudinal medication-adherence data.
- MIMIC-IV: hospital EHR data; not a dedicated outpatient longitudinal T2D medication-response cohort.
- SIDIAP: potentially closer primary-care longitudinal data, subject to controlled access and permissions.

### Regulatory and standards
- CDSCO: Guidance Document on Medical Device Software under MDR-2017, published 21 July 2026. Determine applicability through intended-use and functionality assessment.
- Digital Personal Data Protection Rules, 2025: notified 14 November 2025 with phased commencement; verify current commencement provisions and amendments at time of implementation.
- ICMR: Ethical Guidelines for Application of Artificial Intelligence in Biomedical Research and Healthcare: https://www.icmr.gov.in/ethical-guidelines-for-application-of-artificial-intelligence-in-biomedical-research-and-healthcare
- Telemedicine Practice Guidelines / Technology Platform Guidelines: AI/ML platforms do not independently counsel or prescribe; the RMP remains responsible for clinical advice and prescription: https://www.mohfw.gov.in/pdf/Telemedicine.pdf
- ABDM FHIR implementation guide v7.0.0: a possible interoperability reference, not a requirement for MVP and not evidence of ABDM certification.

## Selected primary/official URLs

- IDF Diabetes Atlas: https://diabetesatlas.org/
- RSSDI / KCDD current digital diabetology framework and Technology Survey: https://www.rssdi-kcdd.in/ and https://www.koitafoundation.org/KCDD
- CDSCO MDSW guidance listing: https://www.cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/ ; guidance PDF: https://www.cdsco.gov.in/opencms/export/sites/CDSCO_WEB/Pdf-documents/Guidance-document-on-Medical-Device-Software-under-MDR-2017.pdf
- DPDP Rules 2025 (MeitY portal): https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa ; Gazette notification: https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf
- India Code: https://www.indiacode.nic.in/
- ABDM: https://abdm.gov.in/ ; FHIR implementation guide v7.0.0 (draft build dated 15 July 2026): https://www.snomedctnrc.in/preview/ndhm/fhir/r4/index.html
- TRIPOD+AI: https://www.bmj.com/content/385/bmj-2023-078378
- DARE T2DM longitudinal Transformer (published 15 May 2025): https://www.sciencedirect.com/science/article/pii/S0957417425004981
- DiaTrend (Scientific Data): https://www.nature.com/articles/s41597-023-02469-5
- ShanghaiT2DM dataset paper: https://www.nature.com/articles/s41597-023-01940-7
- DARE DOI: https://doi.org/10.1016/j.eswa.2025.126876
- Tarumi et al. 2022 DOI: https://doi.org/10.1016/j.jbi.2022.104001
- Chen et al. 2024 DOI: https://doi.org/10.1016/j.diabres.2023.111033
- UCI Diabetes 130-US Hospitals: https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008

## Claims policy
Before public use, every citation must be re-opened and verified. Record exact title, authors, year, venue, DOI/URL, population, outcome, data access, validation design and limitations. Do not compare AUC values from unrelated cohorts/tasks as head-to-head performance. Do not claim absence of a feature in a competitor from a quick web scan.
