# MIND-DM — Intended Use Statement (Version 1.0)

**Document Identifier:** `V2-P03-IUS-01`  
**Version:** 1.0 (Draft for Regulatory and Clinical Expert Review)  
**Date:** 2026-11-07  
**Jurisdiction Focus:** India (Central Drugs Standard Control Organisation - CDSCO) with cross-reference to US FDA and EU MDR standards  
**Regulatory Position:** Non-Device Clinical Decision Support (CDS) System  

---

## 1. Formal Intended Use Statement

> **The MIND-DM (Medication-Aware Longitudinal Diabetes Management) System is a clinician-facing, software-based clinical intelligence and longitudinal data synthesis platform intended for use by licensed healthcare practitioners (physicians, endocrinologists, and diabetologists) in outpatient ambulatory care settings.**
>
> **The system aggregates, standardizes, and longitudinally displays laboratory measurements, medication history records, and physiological trends for adult patients diagnosed with Type 2 Diabetes Mellitus (T2DM). The system provides non-diagnostic, informational risk indicators and longitudinal trajectory visualizations to assist qualified clinicians in reviewing disease progression, evaluating medication adherence patterns, and planning follow-up care.**
>
> **MIND-DM does NOT provide autonomous medical diagnoses, does NOT recommend specific pharmaceutical molecules or dosage adjustments, and does NOT perform emergency or acute triage. The software is designed so that the healthcare professional can independently review the basis for all displayed information, and the treating clinician retains sole and final medical authority for all diagnostic, therapeutic, and prescribing decisions.**

---

## 2. Scope & Target Attributes

### 2.1 Intended Patient Population
- **Condition:** Adult patients (aged 18 years and older) clinically diagnosed with Type 2 Diabetes Mellitus (ICD-10 code: E11).
- **Setting:** Outpatient clinics, private endocrinology practices, and ambulatory diabetes centers.
- **Data Prerequisite:** Patients with at least two documented clinical encounters or historical laboratory measurements across a minimum 90-day longitudinal span.

### 2.2 Intended User Population
- **Primary Users:** Licensed Medical Practitioners registered with the National Medical Commission (NMC) or State Medical Councils (MBBS, MD Medicine, DM Endocrinology, DNB Medicine/Endocrinology, or certified Diabetology Fellows).
- **Secondary Users:** Registered Nurses, Certified Diabetes Educators, and Clinic Administrators acting under the direct supervision of a licensed physician.

### 2.3 Operating Environment
- Modern desktop and web environments (Chrome, Edge, Firefox) in outpatient consultation cabins with secure network connectivity.
- Integration via secure REST APIs with certified Electronic Medical Record (EMR) and Hospital Information Systems (HIS).

---

## 3. Indications for Use

MIND-DM is indicated for:
1. **Longitudinal Glycemic & Metabolic Review:** Consolidating disparate historical episodic lab records (HbA1c, fasting/postprandial glucose, lipid profiles, renal function markers) into a chronologically ordered, normalized visual timeline.
2. **Medication Intelligence & Reconciliation Support:** Visualizing prescribed medications alongside dispensing records and calculated adherence metrics (e.g., Proportion of Days Covered) to assist the physician in evaluating compliance.
3. **Calibrated Trajectory Decision Support:** Providing calibrated, non-binding statistical forecasts of glycemic trends with transparent prediction intervals to highlight patients at elevated risk of glycemic progression between regular quarterly follow-ups.

---

## 4. Contraindications & Explicit Exclusions (Black Box Boundaries)

The MIND-DM System is **STRICTLY CONTRAINDICATED** and excluded from the following clinical contexts:

1. **NO Autonomous Prescription or Dose Titration:** The system shall never generate automated prescription orders, titrate insulin units, or modify oral anti-diabetic dosages.
2. **NO Acute Triage or Emergency Resuscitation:** The system is not designed or intended for acute diabetic emergencies, including Diabetic Ketoacidosis (DKA), Hyperosmolar Hyperglycemic State (HHS), or severe neuroglycopenic hypoglycemia ($<54\text{ mg/dL}$).
3. **NO Inpatient / Critical Care / ICU Monitoring:** The software is contraindicated for inpatient bed-side monitoring, continuous intravenous insulin infusion protocols, or real-time ICU telemetry.
4. **NO Pediatric Populations:** The system is contraindicated for individuals under 18 years of age (pediatric diabetes physiology and glycemic targets differ fundamentally from adult T2DM).
5. **NO Gestational Diabetes Mellitus (GDM):** The system is not calibrated for pregnancy-associated glycemic alterations or gestational diabetes management.
6. **NO Primary Diagnosis:** The system shall not be used to establish a de novo diagnosis of diabetes in previously undiagnosed individuals.
7. **NO Direct-to-Consumer / Autonomous Patient Use (MVP):** In the MVP release, the software is strictly clinician-facing; it shall not output unmediated risk forecasts directly to patients without physician interpretation.

---

## 5. Regulatory Non-Device CDS Criteria Assessment

To satisfy the statutory criteria for non-device Clinical Decision Support under US FDA Section 520(o)(1)(E) and CDSCO Medical Device Rules 2017:

| Criterion | Statutory Requirement | MIND-DM Architectural Implementation | Conformance Status |
|:---|:---|:---|:---:|
| **Criterion 1** | Software is NOT intended to acquire, process, or analyze medical images or signals from IVD/device hardware directly. | MIND-DM ingests post-processed discrete EHR/lab values and tabular records; it does not process raw biosensor electrical signals or imaging DICOM files. | **COMPLIANT** |
| **Criterion 2** | Intended to display, analyze, or print medical information about a patient. | Displays longitudinal lab histories, medication timelines, and demographic summaries. | **COMPLIANT** |
| **Criterion 3** | Intended to support or provide recommendations to a healthcare professional about prevention, diagnosis, or treatment. | Provides non-prescriptive deterioration risk warnings and trajectory graphs. | **COMPLIANT** |
| **Criterion 4** | Intended to enable the healthcare professional to independently review the basis for the recommendations. | Every card and curve provides one-click provenance back to raw source dates, lab records, and calculation methodologies. | **COMPLIANT** |
