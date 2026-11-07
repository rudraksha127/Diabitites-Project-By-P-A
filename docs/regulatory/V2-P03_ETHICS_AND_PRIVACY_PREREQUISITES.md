# MIND-DM — Ethics & Privacy Prerequisites for Clinical Research & Deployment

**Document Identifier:** `V2-P03-ETH-01`  
**Compliance Standards:**  
1. ICMR National Ethical Guidelines for Biomedical and Health Research Involving Human Participants (2017)  
2. Digital Personal Data Protection Act 2023 (DPDP Act, India)  
3. ABDM Health Data Management Policy (National Health Authority, India)  
4. ISO/IEC 27001 & ISO 27701 (Information Security & Privacy Management)  

---

## 1. Ethics Governance Framework

### 1.1 Institutional Ethics Committee (IEC) Mandate
Any prospective evaluation, retrospective model validation on patient charts, or pilot deployment in an active clinic setting requires prior review and formal written approval by an Institutional Ethics Committee (IEC) registered with the Central Drugs Standard Control Organisation (CDSCO) / Department of Health Research (DHR).

### 1.2 Review Typology & Pathways

| Study Typology | Description | Ethics Pathway | Consent Requirement |
|:---|:---|:---|:---|
| **Type 1: Secondary Retrospective Research** | Retrospective analysis of historical de-identified electronic medical records to benchmark statistical and boosting models. | Expedited Review / Exemption from Full Committee Review | Formal **Waiver of Consent** requested under Section 5, Box 5.2 of ICMR 2017 Guidelines (impracticable to obtain consent; minimal risk; strictly de-identified data). |
| **Type 2: Prospective Shadow-Mode Pilot** | Real-time ingestion of clinic records; system generates predictions and timelines in silent background mode without displaying results to clinicians. | Full Committee Review | Waiver of individual patient consent or broad institutional research notice, provided no patient care decisions are altered. |
| **Type 3: Active Clinician-Assisted Pilot** | Clinicians view MIND-DM longitudinal timelines and calibrated CDS cards during active consultations. | Full Committee Review | Institutional approval + Patient Information Sheet (PIS) & Informed Consent Form (ICF) approved by IEC. |

---

## 2. De-Identification & Privacy Technical Specifications

### 2.1 Transformation Protocol for Retrospective Datasets

Prior to transferring any real clinical dataset into development, research, or training environments, the data pipeline must execute deterministic de-identification:

1. **Direct Identifier Stripping:** Complete permanent removal of:
   - Patient Full Name, Alias, and Guardian Name.
   - Government Identifiers: Aadhaar Number, ABHA Address (Ayushman Bharat Health Account), PAN Card, Voter ID.
   - Contact Data: Mobile Number, Landline, Email Address, Emergency Contact.
   - Institutional Identifiers: Hospital IP/OP Registration Numbers (replaced with salted cryptographic hash: `SHA256(MRN + PEPPER)`).
2. **Temporal Date Shifting (Jittering):**
   - Calendar dates cannot be retained in cleartext.
   - For each patient, a random integer delta $k_i \in [-180, +180]$ days is generated from a secure key.
   - All encounter dates, lab collection timestamps, and prescription dates are shifted by exactly $k_i$.
   - **Crucial Invariant:** The exact relative elapsed time ($\Delta t$) between consecutive clinical events (e.g., days between HbA1c tests, days between prescription refills) is preserved 100% bit-for-bit, ensuring zero loss of time-series dynamics.
3. **Geographic Generalization:**
   - Detailed street address, ward, and village names deleted.
   - PIN Code truncated to the first 3 digits (or mapped to broad urban/rural classification).
4. **Extreme Age Top-Coding:**
   - Any patient age recorded as $\ge 89$ years is top-coded to `89+` to prevent re-identification through demographic outliers.

---

## 3. Digital Personal Data Protection Act (DPDP Act 2023) Architecture

### 3.1 Role Definitions
- **Data Principal:** The individual patient whose health data is processed.
- **Data Fiduciary:** The healthcare institution (clinic, hospital, or diagnostic center) that collects patient data and determines the purpose of processing.
- **Data Processor:** MIND-DM Technologies, providing software infrastructure to process data strictly on instructions of the Data Fiduciary.

### 3.2 Statutory Obligations Implemented in Code
1. **Notice & Consent Logging:** For active clinical deployments, the system provides digital logging of patient consent notices, recorded with timestamp and purpose code.
2. **Purpose Limitation:** Health data ingested for clinical decision support shall never be repurposed for secondary advertising, commercial monetization, or non-clinical profiling.
3. **Right to Erasure & Correction:** API endpoints (`DELETE /api/v1/patients/{id}/data`) provide complete programmatic erasure and purging of all tenant-associated records upon verified Data Principal request.
4. **Data Localization:** Zero processing, backup, or transit outside the Republic of India. Hosting restricted exclusively to MeitY-empanelled cloud regions (AWS ap-south-1 Mumbai / Azure Central India).
