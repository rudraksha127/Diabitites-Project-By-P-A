# Glossary

## Project Terms

| Term | Definition |
|------|------------|
| **MIND-DM** | Medication-Aware Longitudinal Diabetes Management |
| **CDS** | Clinical Decision Support |
| **RMP** | Registered Medical Practitioner |
| **ABDM** | Ayushman Bharat Digital Mission (India) |
| **ABHA** | Ayushman Bharat Health Account |
| **HIP** | Health Information Provider |
| **FHIR** | Fast Healthcare Interoperability Resources (HL7) |

## Clinical Terms

| Term | Definition |
|------|------------|
| **T1DM** | Type 1 Diabetes Mellitus |
| **T2DM** | Type 2 Diabetes Mellitus |
| **CGM** | Continuous Glucose Monitoring |
| **SMBG** | Self-Monitoring of Blood Glucose |
| **HbA1c** | Glycated Hemoglobin (3-month glucose average) |
| **TIR** | Time In Range (70-180 mg/dL) |
| **TBR** | Time Below Range (<70 mg/dL) |
| **TAR** | Time Above Range (>180 mg/dL) |
| **MPR** | Medication Possession Ratio |
| **PDC** | Proportion of Days Covered |

## Technical Terms

| Term | Definition |
|------|------------|
| **Track A** | CGM-focused cohort (Shanghai T1DM/T2DM datasets) |
| **Track B** | T2D-focused cohort (UCI Diabetes 130-US hospitals) |
| **Irregular Time Series** | Observations with non-uniform, patient-specific sampling intervals |
| **Medication Ledger** | Canonical timeline of medication events with evidence grading |
| **Evidence Grade** | Classification of medication event source (prescribed/dispensed/reported/verified) |
| **Shadow Mode** | Background inference without clinical exposure, for concordance auditing |
| **Conformal Prediction** | Distribution-free prediction sets with guaranteed coverage |
| **Temperature Scaling** | Post-hoc calibration method for neural network outputs |
| **TreeSHAP** | SHAP values for tree-based models (fast, exact) |

## Data Quality Terms

| Term | Definition |
|------|------------|
| **MCAR** | Missing Completely At Random |
| **MAR** | Missing At Random |
| **MNAR** | Missing Not At Random |
| **SNR** | Signal-to-Noise Ratio |
| **Imputation** | Filling missing values with estimated substitutes |
| **Carry Forward** | Last observation carried forward (LOCF) |
| **Interpolation** | Estimating values between known observations |

## Model Terms

| Term | Definition |
|------|------------|
| **AUROC** | Area Under Receiver Operating Characteristic Curve |
| **AUPRC** | Area Under Precision-Recall Curve |
| **ECE** | Expected Calibration Error |
| **Brier Score** | Mean squared error of probabilistic predictions |
| **Calibration** | Alignment between predicted probabilities and observed frequencies |
| **Discrimination** | Ability to separate classes (ranking performance) |
| **Landmarking** | Time-dependent prediction at fixed landmarks |
| **Temporal Fusion** | Combining irregular time series, static features, and event data |

## Deployment Terms

| Term | Definition |
|------|------------|
| **Vercel** | Frontend hosting platform (React/Vite) |
| **Render** | Backend hosting platform (Python/FastAPI) |
| **ASGI** | Asynchronous Server Gateway Interface |
| **UV** | Fast Python package installer (replaces pip) |
| **Alembic** | Database migration tool for SQLAlchemy |
| **Procfile** | Process declaration for Render/Heroku |

## Abbreviations

| Abbreviation | Full Form |
|--------------|-----------|
| **API** | Application Programming Interface |
| **CI/CD** | Continuous Integration / Continuous Deployment |
| **E2E** | End-to-End |
| **ML** | Machine Learning |
| **DL** | Deep Learning |
| **XAI** | Explainable AI |
| **PHI** | Protected Health Information |
| **PII** | Personally Identifiable Information |
| **RBAC** | Role-Based Access Control |
| **JWT** | JSON Web Token |
| **HMAC** | Hash-based Message Authentication Code |
| **SHA** | Secure Hash Algorithm |
| **SQL** | Structured Query Language |
| **ORM** | Object-Relational Mapping |
| **UI** | User Interface |
| **UX** | User Experience |
| **SPA** | Single Page Application |
| **SSR** | Server-Side Rendering |
| **CSR** | Client-Side Rendering |