# MIND-DM — Workflow Activity & BPMN Diagrams

**Document Identifier:** `V2-P06-DIAG-01`  
**Version:** 1.0 (Authoritative Process Modeling)  
**Standard Compliance:** BPMN 2.0 / Flowchart Syntax  
**Status:** Approved for System Implementation  

---

## 1. Overview & Diagram Conventions

This document contains executable Mermaid activity and process flow diagrams for each of the eleven core workflows defined in `V2-P06_USE_CASE_CATALOG.md`.

Diagram styling conventions:
- **Rectangles (`[...]`):** Standard processing steps or system actions.
- **Diamonds (`{...}`):** Decision gates, schema validations, and conditional branches.
- **Parallelograms (`[/.../]`):** User inputs and uploads.
- **Cylinders (`[(...)]`):** Database commits, persistence, and audit logging.
- **Hexagons / Stadiums (`([...])`):** Process start and termination nodes.

---

## 2. Activity Diagrams for Core Workflows

### 2.1 WF-01: Clinic & Staff Onboarding Activity Flow

```mermaid
flowchart TD
    Start([Start: Clinic Onboarding]) --> AdminLogin[Clinic Admin Logs In via TOTP MFA]
    AdminLogin --> EnterProfile[Enter Clinic Profile & Registration Details]
    EnterProfile --> InviteStaff[Enter Staff Email, Role & Medical Council ID]
    InviteStaff --> ValCouncil{Valid MCI/NMC/Nursing Format?}
    ValCouncil -- No --> ShowValErr[Display Validation Error] --> InviteStaff
    ValCouncil -- Yes --> GenToken[Generate Cryptographic Token: TTL 48h]
    GenToken --> SendEmail[Dispatch Invitation Email]
    SendEmail --> StaffClick[Staff Clicks Link & Enters Setup]
    StaffClick --> ValToken{Token Valid & Non-Expired?}
    ValToken -- No --> TokenErr[Display Expired/Invalid Token Error] --> EndFail([Termination: Setup Failed])
    ValToken -- Yes --> SetPass[Create Password: NIST SP 800-63B]
    SetPass --> EnrollMFA[Enroll TOTP Authenticator]
    EnrollMFA --> AcceptPolicy[Accept Privacy & Data Security Policy]
    AcceptPolicy --> CommitUser[(Commit User & Membership to Database)]
    CommitUser --> AuditOnboard[(Log Audit Event: STAFF_ONBOARDED)]
    AuditOnboard --> EndSuccess([Termination: Account Active])
```

---

### 2.2 WF-02: Patient Registration & Identity Matching Flow

```mermaid
flowchart TD
    Start([Start: Patient Registration]) --> InputData[/Input Demographics: Name, DOB/Age, Sex, Phone, ABHA/]
    InputData --> HashPhone[Compute HMAC-SHA256 Phone Hash with Tenant Salt]
    HashPhone --> DetMatch{Deterministic Match on PhoneHash + DOB or ABHA?}
    
    DetMatch -- Yes: Exact Match --> ShowDupModal1[Present Immediate Duplicate Match Record]
    ShowDupModal1 --> Choice1{User Decision}
    Choice1 -- Attach Encounter --> AttachRec[(Attach New Encounter to Existing Patient)] --> EndAttach([Finished: Re-linked])
    Choice1 -- Register New --> MandatoryReason[/Enter Mandatory Non-Duplicate Override Reason/]
    
    DetMatch -- No --> ProbMatch[Execute Double Metaphone on Name + Age Range ±2y]
    ProbMatch --> CheckScore{Similarity Score >= 0.70?}
    CheckScore -- Yes: Probable Duplicate --> ShowDupModal2[Present Duplicate Candidate Review Card]
    ShowDupModal2 --> Choice2{User Decision}
    Choice2 -- Same Patient --> AttachRec
    Choice2 -- Distinct Patient --> MandatoryReason
    
    CheckScore -- No: Unique Record --> CreateUUID[Generate Patient UUIDv4]
    MandatoryReason --> CreateUUID
    CreateUUID --> SavePatient[(Insert into patients Table: Tenant Isolated)]
    SavePatient --> AuditReg[(Log Audit: PATIENT_REGISTERED)]
    AuditReg --> EndSuccess([Finished: Patient Record Active])
```

---

### 2.3 WF-03: Consent & Privacy Authorization Flow

```mermaid
flowchart TD
    Start([Start: DPDP Notice Presentation]) --> ShowNotice[Display Multilingual Clear Notice: Sec 5 DPDP]
    ShowNotice --> GranularOptions[/Granular Checkboxes: Clinical Care, Reminders, Research/]
    GranularOptions --> CheckMandatory{Clinical Care Purpose Granted?}
    CheckMandatory -- No --> BlockClin[Display Block: Platform Cannot Process Care Without Consent] --> EndBlock([Termination: Care Aborted])
    CheckMandatory -- Yes --> RecordChoice[Capture Specific Purpose Grants & Language]
    RecordChoice --> ComputeHash[Compute SHA-256 Consent Artifact Hash]
    ComputeHash --> SaveConsent[(Insert patient_consents Record with Expiry Date)]
    SaveConsent --> CheckResearch{Research Consent Granted?}
    CheckResearch -- Yes --> SetFlagTrue[Set consent_research = TRUE]
    CheckResearch -- No --> SetFlagFalse[Set consent_research = FALSE: Exclude from Research ETL]
    SetFlagTrue --> AuditConsent[(Log Immutable Audit: CONSENT_GRANTED)]
    SetFlagFalse --> AuditConsent
    AuditConsent --> EndSuccess([Finished: Consent Active])
```

---

### 2.4 WF-04: Structured Data Import (Batch Ingestion) Flow

```mermaid
flowchart TD
    Start([Start: Batch File Upload]) --> UploadFile[/Care Coordinator Uploads CSV / JSON / PDF/]
    UploadFile --> CalcHash[Calculate File SHA-256 Checksum]
    CalcHash --> BeginTx[(Begin Database Transaction: Ingestion Batch)]
    BeginTx --> ParseRows[Parse File Rows against Canonical Schema]
    ParseRows --> RowLoop{More Rows to Process?}
    
    RowLoop -- Yes --> InspectRow[Extract Collection Time, Reported Time, Test, Value, Unit]
    InspectRow --> ValBounds{Value in Physiological Bounds & Valid Unit?}
    ValBounds -- Yes --> NormUnits[Convert Units to Canonical SI: e.g. mmol/L -> mg/dL]
    NormUnits --> StageRow[(Insert into Staging Table: Batch Linked)] --> RowLoop
    ValBounds -- No --> FlagQuarantine[(Insert into quarantined_observations with Error Code)] --> RowLoop
    
    RowLoop -- No --> CheckQuarantine{Any Quarantined Rows?}
    CheckQuarantine -- No Quarantined Rows --> CommitAll[(Commit Observations & Mark Batch COMMITTED)]
    CommitAll --> AuditCommit[(Log Audit: BATCH_COMMITTED)] --> EndSuccess([Finished: 100% Ingested])
    
    CheckQuarantine -- Has Quarantined Rows --> PartialCommit[(Mark Batch PARTIALLY_QUARANTINED)]
    PartialCommit --> NotifyCoordinator[Display Quarantine Queue: Needs Manual Curation]
    NotifyCoordinator --> UserAction{Coordinator Action}
    UserAction -- Fix/Map Outliers --> RevalidateRows[Re-validate Corrected Rows] --> CommitAll
    UserAction -- Discard Faulty Rows --> DiscardFaulty[(Purge Corrupt Rows, Commit Clean Rows)] --> AuditCommit
    UserAction -- Full File Rollback --> TriggerRollback[Trigger Atomic Batch Deletion]
    TriggerRollback --> RollbackDB[(Rollback Transaction / Cascade Delete Batch)]
    RollbackDB --> AuditRollback[(Log Audit: BATCH_REVERTED)] --> EndRollback([Finished: Batch Reverted])
```

---

### 2.5 WF-05: Point-of-Care Manual Entry & Vitals Flow

```mermaid
flowchart TD
    Start([Start: Record Vitals]) --> OpenForm[Open Point-of-Care Vitals Intake Form]
    OpenForm --> InputVitals[/Enter SBP, DBP, Weight, Height, Capillary Glucose/]
    InputVitals --> CalcBMI[System Calculates BMI Automatically]
    CalcBMI --> CheckPhysio{Are Values within Plausible Physiological Bounds?}
    CheckPhysio -- Out of Hard Bounds: Impossible --> HardError[Show Red Error: Physically Impossible Value] --> InputVitals
    CheckPhysio -- Within Normal Range --> SaveDirect[(Insert Observation: SOURCE_MANUAL)]
    CheckPhysio -- Extreme Plausible: e.g. SBP > 180 or BG < 50 --> YellowWarning[Show Critical Value Confirmation Warning]
    YellowWarning --> ConfirmCheck{User Confirms Re-measurement?}
    ConfirmCheck -- No --> InputVitals
    ConfirmCheck -- Yes --> SaveDirect
    SaveDirect --> AuditVitals[(Log Audit: VITALS_RECORDED)]
    AuditVitals --> EndSuccess([Finished: Vitals Available on Timeline])
```

---

### 2.6 WF-06: 5-Tier Medication-Event Capture Flow

```mermaid
flowchart TD
    Start([Start: Record Medication Event]) --> SelectTier[/Select Tier: 1.Prescription / 2.Dispensing / 3.Admin / 4.Self-Report / 5.Verified/]
    SelectTier --> SearchDrug[/Search Indian Commercial Brand or Generic Name/]
    SearchDrug --> MatchConcept{Concept Exists in RxNorm/Brand Catalog?}
    
    MatchConcept -- Yes --> AutoFill[Auto-fill Generic Ingredients & Pharmacological Class]
    MatchConcept -- No --> UnmappedDrug[Mark UNMAPPED_BRAND: Request Manual Molecule & Strength]
    
    AutoFill --> EnterDose[/Enter Dosage, Frequency, Days of Supply, Start Date/]
    UnmappedDrug --> EnterDose
    EnterDose --> TierCheck{Is Event Tier = 2: DISPENSING?}
    
    TierCheck -- Yes --> CalcPDC[Recalculate Rolling 90/180-Day Proportion of Days Covered: PDC]
    CalcPDC --> SaveMed[(Insert medication_events & Update Adherence Cache)]
    
    TierCheck -- No: Self-Report / Prescription --> CheckDiscord{Discordant with Existing Active Prescription?}
    CheckDiscord -- Yes --> FlagDiscord[(Insert Event with DISCORDANCE_FLAGGED Marker)]
    CheckDiscord -- No --> SaveMed
    FlagDiscord --> SaveMed
    SaveMed --> AuditMed[(Log Audit: MEDICATION_EVENT_LOGGED)]
    AuditMed --> EndSuccess([Finished: Medication Ledger Updated])
```

---

### 2.7 WF-07: Observation Timeline Assembly Flow

```mermaid
flowchart TD
    Start([Start: Timeline Query]) --> RecvRequest[Receive GET /patients/id/timeline?window_months=24]
    RecvRequest --> CheckCache{Timeline JSON in Redis Cache?}
    CheckCache -- Yes: Cache Hit --> DeliverResponse[Stream JSON to Client]
    
    CheckCache -- No: Cache Miss --> QueryDB[(Query observations, vitals, medication_events via Tenant RLS)]
    QueryDB --> SortEvents[Sort Strictly by specimen_collection_time in Asia/Kolkata Timezone]
    SortEvents --> TransformDual[Build Dual Representation: Canonical SI + Raw Laboratory Value]
    TransformDual --> CalcSlopes[Compute 24-Month eGFR CKD-EPI Slope & Baseline HbA1c Delta]
    CalcSlopes --> AttachPDC[Attach Rolling 180-Day Medication PDC Overlay]
    AttachPDC --> GenerateSignatures[Compute SHA-256 Provenance Signatures for Nodes]
    GenerateSignatures --> SaveCache[(Store Assembled Timeline in Redis: TTL 15m)]
    SaveCache --> DeliverResponse
    
    DeliverResponse --> RenderClient[Frontend Canvas Renders Interactive Timeline in < 1.5s]
    RenderClient --> AuditView[(Log Audit: TIMELINE_VIEWED)]
    AuditView --> EndSuccess([Finished: Timeline Displayed])
```

---

### 2.8 WF-08: Duplicate Candidate Detection & Merge Flow

```mermaid
flowchart TD
    Start([Start: Duplicate Merge Review]) --> OpenQueue[Clinician Opens Duplicate Resolution Queue]
    OpenQueue --> CompareSideBySide[System Renders Side-by-Side Demographic & Clinical Profiles]
    CompareSideBySide --> ClinicalDecision{Clinician Verifies Clinical Identity}
    
    ClinicalDecision -- Not Same Patient --> MarkDistinct[(Insert Constraint: Non-Duplicate Pair)]
    MarkDistinct --> AuditDistinct[(Log Audit: PATIENTS_MARKED_DISTINCT)] --> EndDistinct([Finished: Kept Separate])
    
    ClinicalDecision -- Same Patient: Approve Merge --> SelectPrimary[/Select Primary Record A: Surviving Record/]
    SelectPrimary --> RequireAuth[/Prompt Mandatory Re-authentication: Password / TOTP/]
    RequireAuth --> ValAuth{Credentials Valid?}
    ValAuth -- No --> DenyMerge[Reject Merge Request] --> EndFail([Termination: Auth Failed])
    ValAuth -- Yes --> AtomicMergeTx[(Begin Atomic Merge Transaction)]
    
    AtomicMergeTx --> ReassignObs[(Reassign All observations Foreign Keys: B -> A)]
    ReassignObs --> ReassignMeds[(Reassign All medication_events Foreign Keys: B -> A)]
    ReassignMeds --> ReassignEnc[(Reassign All encounters & notes Foreign Keys: B -> A)]
    ReassignEnc --> CreateAlias[(Insert patient_aliases: B Resolves to A)]
    CreateAlias --> UpdateRecordB[(Set Record B Status = MERGED, merged_into = A)]
    UpdateRecordB --> CommitTx[(Commit Merge Transaction)]
    CommitTx --> AuditMerge[(Log Audit: PATIENTS_MERGED with Full Relink Manifest)]
    AuditMerge --> EndSuccess([Finished: Records Consolidated])
```

---

### 2.9 WF-09: Pre-Consultation Longitudinal Review Flow

```mermaid
flowchart TD
    Start([Start: Consultation Review]) --> SelectPatient[/Clinician Selects Patient from Outpatient Roster/]
    SelectPatient --> LoadSummary[MIND-DM Renders 30-Second Glanceable Summary]
    LoadSummary --> ClinicianInspects[Doctor Inspects HbA1c Trajectory, eGFR, BP & Adherence Badge]
    ClinicianInspects --> ClickProvenance{Doctor Clicks Suspicious Data Point on Timeline?}
    
    ClickProvenance -- Yes --> OpenModal[Display Provenance Popover: Raw Lab PDF, Lab Name, Reported Time]
    OpenModal --> ResumeConsult[Doctor Resumes Patient Consultation]
    ClickProvenance -- No --> ResumeConsult
    
    ResumeConsult --> DiscussGaps[Doctor Addresses Adherence Gaps & Lifestyle Barriers with Patient]
    DiscussGaps --> OpenDocPane[Open Consultation Documentation Pane]
    OpenDocPane --> EnterNotes[/Select Impression, Update Therapy Guidance, Order Next Lab/]
    EnterNotes --> SignEncounter[Doctor Clicks Sign Encounter Note]
    SignEncounter --> CommitEncounter[(Insert encounter Record in SIGNED State)]
    CommitEncounter --> AuditSign[(Log Audit: ENCOUNTER_SIGNED)]
    AuditSign --> EndSuccess([Finished: Encounter Completed])
```

---

### 2.10 WF-10: Clinical Safety Warning & CDS Review Flow

```mermaid
flowchart TD
    Start([Start: CDS Warning Evaluation]) --> CheckTier{Operational Release Tier?}
    CheckTier -- Tier 1: Shadow-Mode --> ExecShadow[Execute Model Inferences in Background]
    ExecShadow --> LogShadow[(Log Predictions to shadow_model_inferences)] --> EndShadow([Silent: No UI Render])
    
    CheckTier -- Tier 2: Assistive CDS --> CheckSufficiency{Historical Data Meets Sufficiency Criteria?}
    CheckSufficiency -- No: Data Sparse --> RenderAbstain[Display Status: Prediction Abstained due to Sparse History] --> EndAbstain([Finished: No Alert])
    
    CheckSufficiency -- Yes --> RunConformal[Compute Calibrated Conformal Prediction: >= 90% Coverage]
    RunConformal --> EvalThreshold{Projected Deterioration Exceeds Safety Threshold?}
    EvalThreshold -- No --> RenderNormal[Render Standard Neutral Trajectory] --> EndNormal([Finished])
    
    EvalThreshold -- Yes --> RenderCard[Render Amber Assistive Warning Card with Conformal Interval]
    RenderCard --> ShowDisclaimer[Display Mandatory Statutory Non-Device Watermark]
    ShowDisclaimer --> DoctorReview{Clinician Actions}
    DoctorReview -- Acknowledge & Act --> LogAck[(Insert cds_acknowledgments: Action Recorded)]
    DoctorReview -- Dismiss Alert --> EnterDismissReason[/Enter Reason for Dismissal/] --> LogDismiss[(Insert cds_acknowledgments: Dismissed)]
    
    LogAck --> AuditCDS[(Log Audit: CDS_WARNING_REVIEWED)]
    LogDismiss --> AuditCDS
    AuditCDS --> EndSuccess([Finished: Warning Processed])
```

---

### 2.11 WF-11: Audit Ledger, Provenance & Subject Rights Flow

```mermaid
flowchart TD
    Start([Start: Audit & Subject Rights]) --> SubPathChoice{Select Sub-Workflow}
    
    SubPathChoice -- Sub-Path A: Audit Log Verification --> QueryAudit[/Admin Queries Audit Logs by Filter/]
    QueryAudit --> VerifyChains[Verify HMAC SHA-256 Chained Hash Sequence on Blocks]
    VerifyChains --> HashMatch{All Block Hashes Match?}
    HashMatch -- No: Tampering Detected --> RaiseSecurityAlert[Trigger Critical SIEM Alert & Lock Exports] --> EndAlert([Termination: Breach Alert])
    HashMatch -- Yes: Valid Chain --> DisplayValid[Render Verified Badge: 100% Tamper Evident] --> EndAudit([Finished: Audit Inspected])
    
    SubPathChoice -- Sub-Path B: DPDP Subject Rights --> RecvReq[/Receive Subject Request: Right to Access or Erasure/]
    RecvReq --> ValPatientIdentity{Verify Patient Identity & Mandate}
    ValPatientIdentity -- Failed --> RejectReq[(Log Request Rejected: Identity Unverified)] --> EndReject([Termination])
    ValPatientIdentity -- Verified --> CheckType{Request Type}
    
    CheckType -- Right to Access --> CompileRecords[Compile Full Clinical History, Meds, Audit Logs]
    CompileRecords --> GenEncryptedZip[Generate Password-Protected Encrypted ZIP/PDF]
    GenEncryptedZip --> DispatchSubject[Provide Download to Data Principal within 72h SLA]
    DispatchSubject --> LogFulfill[(Update subject_rights_requests = FULFILLED)] --> EndSuccess([Finished])
    
    CheckType -- Right to Erasure --> CheckRetention{Medical Council 3-Year Retention Rule Applies?}
    CheckRetention -- Yes: Active Medical Records --> PseudoData[Pseudonymize Identity: Retain De-identified Clinical Data]
    CheckRetention -- No: Non-essential PII --> PurgePII[(Permanently Anonymize Identity Markers)]
    PseudoData --> LogFulfill
    PurgePII --> LogFulfill
```
