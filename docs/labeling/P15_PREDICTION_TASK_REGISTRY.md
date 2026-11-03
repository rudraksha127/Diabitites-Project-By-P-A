# MIND-DM — Prompt 15: Prediction Task Registry & Feasibility Matrix

## 1. Executive Overview

The **Prediction Task Registry** of **MIND-DM** establishes formal, version-controlled definitions for all predictive modeling objectives across the two independent research tracks:
- **Track A: CGM Time-Series Intelligence** (Ambulatory continuous glucose monitoring cohorts: Shanghai T1DM & Shanghai T2DM)
- **Track B: Longitudinal Type 2 Diabetes & Inpatient Intelligence** (Acute inpatient EHR cohort: UCI 130-US Hospitals)

Every task is governed by an immutable [`PredictionTaskContract`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/labeling/task_contract.py) defining 25 required operational, biostatistical, and clinical fields.

---

## 2. Master Task Feasibility Matrix

In accordance with scientific integrity and regulatory healthcare standards, **tasks are never forced into datasets that lack required clinical measurements**. Where an outcome or baseline observation is absent, the task is strictly classified as `BLOCKED` or `PROPOSED`.

| Task ID | Task Name | Track | Type | Feasibility Status | Primary Datasets | Clinical Reference Standard |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`TASK_A1`** | Future Glucose Value Regression | Track A | Continuous Regression | **`ACTIVE`** | Shanghai T1DM, Shanghai T2DM | ADA (2026); ISO 15197 |
| **`TASK_A2`** | Multi-Step Glucose Forecasting | Track A | Sequence Forecasting | **`ACTIVE`** | Shanghai T1DM, Shanghai T2DM | International CGM Consensus (2017) |
| **`TASK_A3`** | Hypoglycemia Prediction (Level 1 & 2) | Track A | Binary Classification | **`ACTIVE`** | Shanghai T1DM, Shanghai T2DM | ADA Standards of Care (2026), Sec 6 |
| **`TASK_A3_L3`** | Severe Clinical Hypoglycemia | Track A | Binary Classification | **`BLOCKED`** | Shanghai T1DM, Shanghai T2DM | ADA Standards of Care (2026), Sec 6 |
| **`TASK_A4`** | Hyperglycemia Prediction (>180 & >250) | Track A | Binary Classification | **`ACTIVE`** | Shanghai T1DM, Shanghai T2DM | International Consensus on TIR (2019) |
| **`TASK_A5`** | Future Time-In-Range (TIR/TBR/TAR) | Track A | Multi-Output Regression | **`ACTIVE`** | Shanghai T1DM, Shanghai T2DM | International Consensus on TIR (2019) |
| **`TASK_B1`** | Future Continuous HbA1c Regression | Track B | Continuous Regression | **`BLOCKED`** | UCI 130-US Hospitals | ADA Standards of Care (2026), Sec 6 |
| **`TASK_B2`** | Longitudinal HbA1c Deterioration | Track B | Binary Classification | **`PROPOSED`** | UCI 130-US Hospitals | ADA Standards of Care (2026), Sec 6 |
| **`TASK_B3`** | Inpatient Poor Glycemic Control | Track B | Binary Classification | **`ACTIVE`** | UCI 130-US Hospitals | ADA Standards of Care (2026), Sec 16 |
| **`TASK_B4`** | Medication-Aware Readmission Risk | Track B | Binary Classification | **`ACTIVE`** | UCI 130-US Hospitals | CMS HRRP; ADA (2026), Sec 16 |
| **`TASK_B5`** | Incident Cardiovascular MACE | Track B | Time-To-Event | **`BLOCKED`** | UCI 130-US Hospitals | ADA Standards of Care (2026), Sec 10 |
| **`TASK_B6`** | Incident Diabetic Kidney Disease | Track B | Time-To-Event | **`BLOCKED`** | UCI 130-US Hospitals | ADA Standards of Care (2026), Sec 11 |
| **`TASK_B7`** | Incident Diabetic Retinopathy | Track B | Time-To-Event | **`BLOCKED`** | UCI 130-US Hospitals | ADA Standards of Care (2026), Sec 12 |

---

## 3. Detailed Gating Rationale for Blocked Tasks

### 3.1 Task A3_L3: Level 3 Severe Hypoglycemia (`BLOCKED`)
- **Clinical Definition**: An event characterized by altered mental or physical functioning requiring assistance from another person for recovery.
- **Biostatistical Barrier**: Level 3 cannot be established from glucose sensor values alone. Because Shanghai T1DM/T2DM cohorts contain continuous subcutaneous interstitial glucose telemetry without event logs of third-party glucagon administration, paramedic assistance, or hospital emergency admission, defining Level 3 on CGM alone is scientifically invalid.

### 3.2 Task B1: Future Continuous HbA1c Regression (`BLOCKED`)
- **Clinical Requirement**: Prospective continuous HbA1c lab panels (e.g., 7.2%, 8.4%) at 3, 6, and 12 months.
- **Biostatistical Barrier**: UCI 130-US Hospitals is an episodic acute inpatient hospitalization database spanning 1999–2008. Inpatient HbA1c was recorded solely as a qualitative categorical triage test (`Norm`, `>7`, `>8`, `None`) ordered during acute stays. Longitudinal outpatient continuous HbA1c curves over 3–12 months do not exist in this dataset.

### 3.3 Tasks B5, B6, B7: Incident Chronic Complications (`BLOCKED`)
- **Clinical Requirement**: Distinction between *incident* (new-onset) and *prevalent* (pre-existing) microvascular and macrovascular complications, requiring verified disease-free baseline washout ($\ge 12$ months) and multi-year outpatient surveillance.
- **Biostatistical Barrier**: Episodic hospital encounters record discharge ICD-9 codes reflecting acute presenting problems. They lack outpatient ophthalmic fundus photography (retinopathy), serial outpatient eGFR and urinary albumin-to-creatinine ratios (kidney disease), and comprehensive prior medical records to establish pre-index disease-free status.
