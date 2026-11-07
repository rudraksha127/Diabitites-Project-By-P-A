# MIND-DM — Regulatory Question Log & Legal Analysis

**Document Identifier:** `V2-P03-REG-01`  
**Purpose:** Formal log of legal and regulatory questions regarding software classification, clinical liability, and data governance for review by qualified healthcare regulatory counsel.  
**Jurisdictions Covered:** India (Primary - CDSCO / MeitY), United States (Secondary - FDA), European Union (Secondary - EMA / MDR).  

---

## 1. Statutory Frameworks & Regulatory Landscape Overview

### 1.1 India: CDSCO Medical Device Rules (MDR) 2017
Under Rule 3(zb) of the Medical Device Rules, 2017, a "medical device" includes software intended for diagnosis, prevention, monitoring, treatment, or alleviation of any disease or disorder. However, the Central Drugs Standard Control Organisation (CDSCO) distinguishes between active diagnostic/therapeutic devices and clinical data management/decision support tools that serve as an aid to a physician.
- **Key Precedent:** If the software acts solely to display patient data and provide transparent statistical trends where the physician independently evaluates the recommendation, it aligns with Non-Device Clinical Decision Support (CDS).
- **Risk Level:** High regulatory risk if predictive alerts are interpreted as an autonomous diagnostic claim.

### 1.2 India: Digital Personal Data Protection Act 2023 (DPDP Act)
The DPDP Act governs the processing of digital personal data. Health data is categorized as sensitive, requiring explicit notice, verifiable consent, and strict purpose limitation:
- **Data Fiduciary:** The clinic or hospital adopting MIND-DM acts as the primary Data Fiduciary.
- **Data Processor:** The MIND-DM platform operates as a Data Processor on behalf of the clinic.
- **Sovereign Residency:** All health data must be stored and processed within Indian territory (AWS Mumbai ap-south-1 / Azure Central India).

### 1.3 United States: FDA Section 520(o)(1)(E) Clinical Decision Support (CDS) Guidance
The FDA's September 2022 Final Guidance on CDS establishes a strict 4-criterion test to exclude software from the definition of a device. To remain non-device CDS:
- The software must NOT generate time-critical alarms or autonomous alerts that require immediate clinical action.
- The clinician must be able to understand the underlying clinical rationale and independently evaluate the data.

---

## 2. Regulatory Questions Log for External Counsel

| Question ID | Regulatory Domain | Detailed Question for Qualified Counsel | Potential Impact | Current Working Position (Conservative) | Priority |
|:---|:---|:---|:---|:---|:---:|
| **REG-Q01** | CDSCO SaMD Classification | *Does displaying a projected 90-day HbA1c trajectory with conformal prediction intervals trigger classification as a Class B Software as a Medical Device (SaMD) under CDSCO MDR 2017, or does it remain an unregulated clinical decision-support / EHR augmentation tool?* | Requires formal CDSCO manufacturing/import license and clinical trial clearance if SaMD. | Design strictly as Non-Device CDS. Conformal curves are framed as descriptive longitudinal statistical projections, not diagnostic determinations. Clinician retains sole judgment. | **CRITICAL** |
| **REG-Q02** | Telemedicine Practice Guidelines | *Can a registered medical practitioner (RMP) rely on MIND-DM synthesized longitudinal summaries during a synchronous or asynchronous tele-consultation under India's Telemedicine Practice Guidelines (2020)?* | Dictates clinical liability during remote consultations. | The RMP is legally responsible for verifying records; MIND-DM provides verifiable provenance links to allow RMP verification. | **HIGH** |
| **REG-Q03** | DPDP Act 2023 Consent Flow | *Under the DPDP Act 2023, does secondary algorithmic training on de-identified or pseudonymized clinic EHR data require explicit affirmative patient re-consent, or does de-identification under Section 3(c) exempt it from the Act?* | Dictates whether patient consent must be collected before updating ML models. | Retain strict isolation: Models are trained exclusively on open public research datasets or explicitly IRB-consented partner cohorts. Zero silent ingestion of commercial clinic data for model training without explicit consent. | **CRITICAL** |
| **REG-Q04** | Medico-Legal Liability | *If an endocrinologist fails to intensify therapy for a deteriorating patient, can MIND-DM's historical risk calculations be subpoenaed in Indian Consumer Protection Court as evidence of clinical negligence, or vice versa if the software displays an erroneous prediction interval?* | Establishes civil liability exposure for both software vendor and clinician. | Software includes explicit Terms of Service disclaimers: MIND-DM is an informational aid, not a standard of care benchmark. Audit trails record exactly what data was displayed. | **HIGH** |
| **REG-Q05** | ABDM / FHIR Interoperability | *Does integrating with the Ayushman Bharat Digital Mission (ABDM) sandbox require MIND-DM to register as a certified Health Information User (HIU) and Health Information Provider (HIP), and what are the specific data audit requirements?* | Determines architecture for EHR ingestion and patient linking. | Plan architecture to conform with ABDM M1, M2, and M3 milestones using standard FHIR India profiles. | **MEDIUM** |
| **REG-Q06** | CDSCO Rule 11 / CE Mark Alignment | *If MIND-DM expands internationally to the EU, does MDCG 2019-11 automatically classify longitudinal risk scoring as Class IIa or IIb under Rule 11 of EU MDR?* | Substantial cost and time barrier for international expansion. | Treat initial V2 releases as India-first; maintain ISO 13485 and ISO 14971 design controls in technical files to facilitate future CE marking. | **MEDIUM** |

---

## 3. Counsel Engagement Action Plan

1. **Retain Qualified Healthcare Regulatory Counsel:** Prepare formal Instructions to Counsel based on `V2-P03-IUS-01` and `V2-P03-REG-01`.
2. **Draft Clinical Evaluation Plan (CEP):** Prior to initiating clinical trials or commercial pilots, formalize the clinical benefit and clinical safety endpoints.
3. **Establish IEC Submission Protocol:** Ensure all clinical validation studies are backed by registered Institutional Ethics Committee (IEC) approvals conforming to ICMR 2017 guidelines.
