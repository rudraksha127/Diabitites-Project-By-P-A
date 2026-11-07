# MIND-DM — Customer & Clinical Discovery Interview Protocol

**Protocol Identifier:** `V2-P02-PROT-01`  
**Target Environment:** Indian Outpatient Endocrinology & Diabetology Practices  
**Target Roles:**
1. Consultant Endocrinologist / Senior Diabetologist (Clinical User & Decision Champion)
2. Clinic Administrator / Medical Superintendent / Hospital Department Head (Economic Buyer)
3. Diabetes Educator / Care Coordinator / Staff Nurse (Operational User)  
**Methodology:** Semi-structured, contextual inquiry and critical incident technique (CIT)  
**Target Session Length:** 30–45 minutes  
**Evidence Policy:** Ready-to-use research protocol. All field notes and audio recordings must be strictly de-identified (zero Patient Health Information / zero sensitive physician identifying data without consent).

---

## 1. Interviewer Briefing & Pre-Interview Checklist

### 1.1 Objective
To deeply understand the real operational workflow of outpatient diabetes management in India, uncover clinical friction points in longitudinal follow-up, evaluate attitudes towards clinical decision support, and validate economic willingness-to-pay.

### 1.2 Invariants for the Interviewer
- **Never pitch the product upfront:** Seek to understand existing behavior, workarounds, and daily frustrations before presenting any MIND-DM concepts.
- **Probe actual past events:** Ask about the *last patient seen yesterday* or a *challenging case last week* rather than hypothetical generalizations.
- **Watch for 'courtesy bias':** Clinicians often say AI is "interesting" or "useful" out of politeness. Always follow up with: *"When was the last time you paid for or installed software to solve this?"* or *"What would prevent your clinic from adopting this tomorrow?"*
- **Strict PHI Prohibition:** Explicitly instruct participants not to state patient names, phone numbers, or exact residential addresses.

---

## 2. Module A: Clinician (Endocrinologist / Diabetologist) Protocol

### Section A1: Clinical Practice Baseline & Context (5 mins)
1. *"Could you describe your daily clinic setup? Roughly how many patients with Type 2 Diabetes do you consult per morning/evening session?"*
2. *"What is the typical time allocated per follow-up consultation versus a newly diagnosed patient?"*
3. *"What EMR, EHR, or practice management system (e.g., Practo, HealthPlix, Clinicea, proprietary hospital HIS, paper charts) does your clinic currently run?"*

### Section A2: Pre-Consultation & Longitudinal Chart Review (10 mins)
4. *"When a follow-up diabetes patient walks into your cabin, what is the very first document or screen you look at?"*
5. *"How do patients currently present their historical records (e.g., paper physical files, lab printouts, WhatsApp PDFs, patient smartphone apps)?"*
6. *"How much time during the consultation is spent piecing together previous HbA1c values, renal panels (eGFR/creatinine), and past medication changes?"*
7. *"Can you walk me through the last time a patient arrived with missing records or an incomplete medication history? What workaround did you use, and did it impact your treatment plan?"*

### Section A3: Medication Reconciliation & Adherence Reality (10 mins)
8. *"In Indian practice, patients frequently switch brands, take over-the-counter combinations, or skip doses due to cost or gastrointestinal side effects. How do you currently determine what medications the patient is *actually* taking versus what was prescribed at the last visit?"*
9. *"How do you track adherence metrics (like PDC or refill continuity)? Is it entirely self-reported during the interview?"*
10. *"When intensifying therapy (e.g., initiating insulin or adding an SGLT2i / GLP-1 RA), how confident are you that previous therapy failure was true physiological failure rather than non-adherence or dosage errors?"*

### Section A4: Decision Fatigue, Risk Anticipation & AI Attitudes (10 mins)
11. *"What is your biggest anxiety regarding patients between 3-month or 6-month follow-up visits (e.g., undetected renal decline, silent severe hypoglycaemia, treatment inertia)?"*
12. *"If a software tool summarized a patient's 3-year longitudinal trajectory, flag drug adherence discordance, and highlighted subtle deterioration risks, what would it need to prove to earn your trust?"*
13. *"What would make you immediately distrust or uninstall such a tool? (Probe: alert fatigue, incorrect medication parsing, black-box recommendations, slowing down consultation speed)."*
14. *"Under what conditions would you want an alert? What is your tolerance for false positives?"*

### Section A5: Wrap-up & Willingness to Validate (5 mins)
15. *"If you could eliminate one single administrative or record-searching headache from your clinic day, what would it be?"*
16. *"Would you be open to reviewing an interactive prototype of a longitudinal timeline with synthetic patient data and giving us brutal feedback?"*

---

## 3. Module B: Clinic Administrator / Economic Buyer Protocol

### Section B1: Operational & Business Overview (10 mins)
1. *"What are the primary performance and revenue metrics for your outpatient clinic/department (e.g., patient throughput, patient retention rate, lab order completion, consultation revenue)?"*
2. *"What percentage of your diabetes patient cohort returns for regular scheduled follow-ups versus dropping out of care?"*
3. *"What software systems do you currently pay licenses for (e.g., EMR, billing, lab information system, WhatsApp notification gateway)?"*

### Section B2: Purchasing Authority, Budget & Evaluation (15 mins)
4. *"When software or clinical tools are purchased for your practice, who makes the final decision? Who has veto power?"*
5. *"What budget category would a clinical intelligence and documentation tool come from (e.g., IT capital expenditure, clinic operational expenses, doctor enablement budget)?"*
6. *"What would a software product have to demonstrate for your clinic to pay ₹3,000 to ₹10,000 per doctor per month?"*
7. *"Have you ever implemented a software tool that doctors abandoned? What caused the failure?"*

### Section B3: Compliance, Integration & IT Readiness (10 mins)
8. *"What are your clinic's technical and security constraints (e.g., cloud vs on-premise, ABDM/Ayushman Bharat Digital Mission compliance, DPDP Act data privacy requirements)?"*
9. *"How difficult is it to get data out of your current EMR or lab information system? Are there open APIs, or is it a closed database?"*

---

## 4. Module C: Care Coordinator / Diabetes Educator Protocol

### Section C1: Patient Intake & Triage (10 mins)
1. *"What tasks do you perform before the patient enters the doctor's consultation room (e.g., measuring vitals, checking glucometer memory, transcribing lab results into EMR)?"*
2. *"How long does it take you to prepare a single patient chart for the endocrinologist?"*
3. *"What questions do patients ask you most frequently regarding their prescriptions or diet while waiting?"*

### Section C2: Inter-Visit Tracking & Follow-up (10 mins)
4. *"Do you contact patients between clinic visits? If so, via what channel (phone calls, SMS, WhatsApp) and how do you track their responses?"*
5. *"How do you identify which patients are overdue for HbA1c testing or microalbuminuria screening?"*
6. *"What tool would make your daily workflow 50% faster?"*

---

## 5. Post-Interview Synthesis Template

After each interview, the interviewer must complete within 2 hours:
- **Participant Code:** e.g., `P-CLIN-01`, `P-ADMIN-01`
- **Clinic Typology:** Tier 1 Metro Private / Tier 2 Metro Hospital OP / Independent Diabetology Centre
- **Key Quotes (De-identified):** Verbatim phrases highlighting specific pains
- **Current Workarounds Observed:** Physical folders, Excel sheets, handwritten margins
- **Quantified Time Metrics:** Minutes spent on chart review, minutes per consultation
- **Discovered Constraints:** EMR lockdown, patient literacy, regional language requirements
- **Hypothesis Validation:** Marked as Validated (+1), Contradicted (-1), or Inconclusive (0)
