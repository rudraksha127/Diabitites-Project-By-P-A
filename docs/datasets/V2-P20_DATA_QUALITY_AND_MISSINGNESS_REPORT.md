# MIND-DM: Data Quality, Missingness Taxonomy & Epistemic Evaluation
## Stage V2-P20 — Data Platform Pipeline Closure Report

**Document Identifier:** `MIND-SPEC-P20-QUAL-001`  
**Security Classification:** Restricted / Internal Healthcare Engineering  
**Regulatory Alignment:** US FDA 520(o) Non-Device CDS, CDSCO Medical Device Rules 2017, ISO 27799  
**Status:** Canonical & Approved  

---

## 1. Executive Summary & Epistemic Boundaries

In clinical data science, data missingness is almost never an accidental random defect; it is an active clinical process reflecting diagnostic protocols, socioeconomic access, and patient health status.

This document formalizes the **MIND-DM Quality and Missingness Framework** and establishes two non-negotiable scientific invariants:
1. **The Epistemic Boundary on MNAR:** In accordance with modern statistical epidemiology (Rubin 1976; Little & Rubin 2019), **it is mathematically impossible to prove that data are Missing Not at Random (MNAR) from observed data alone**. Any claim that an algorithm "identified MNAR from the observed dataset" is methodologically false because the missing values themselves are unobserved. MIND-DM treats MNAR as a clinical working hypothesis informed by domain context, not an empirical proof.
2. **Prohibition of Universal Mean-Fill:** Imputing missing clinical variables with cohort means artificially shrinks sample variance, artificially deflates standard errors, creates false clinical confidence, and introduces severe bias into non-linear clinical predictors.

---

## 2. Clinical Missingness Taxonomy

MIND-DM classifies longitudinal missingness across four distinct functional categories:

```mermaid
flowchart TD
    A["Longitudinal Data Gap"] --> B{"Originating Clinical Mechanism"}
    B -- "Device Design" --> C["1. Structural Missingness<br/>(e.g. CGM does not measure HbA1c or BP)"]
    B -- "Clinical Guidelines" --> D["2. Protocol / Cadence Missingness<br/>(e.g. HbA1c ordered every 90 days)"]
    B -- "Patient Symptom Severity" --> E["3. Informative / Opportunistic Missingness<br/>(Unwell patients test more frequently)"]
    B -- "Hardware Interruption" --> F["4. Telemetry Gap<br/>(Sensor detachment, shower, warmup)"]
```

| Taxonomy Class | Underlying Biomedical Mechanism | Example Manifestation | Handling Policy in Pipeline |
|:---|:---|:---|:---|
| **1. Structural Missingness** | The variable is conceptually outside the measuring modality's scope. | Shanghai CGM sensor stream contains zero blood pressure records. | Feature matrix explicitly branches by data track; no imputation across tracks. |
| **2. Protocol / Cadence Missingness** | Medical guidelines mandate testing only at discrete intervals (e.g. quarterly HbA1c per ADA/RSSDI). | 89 days of null HbA1c between clinic follow-up visits. | Model receives explicit elapsed time $\Delta t$ and observation indicator $M_t \in \{0, 1\}$. |
| **3. Informative / Opportunistic Missingness** | Clinic visits and fingerstick tests occur when symptoms arise (hypo/hyperglycemia). | Patient tests capillary glucose 6 times during an acute illness, then 0 times for 2 weeks. | Irregular observation cadence treated as an informative clinical signal rather than noise. |
| **4. Sensor Telemetry Gaps** | Transcutaneous glucose sensor attenuation, detachment, or initialization warmup. | Missing 2 hours of CGM readings during sensor warm-up or replacement. | Missingness mask $M_t = 1$; flagged for sensor wear audit; no forward-fill beyond 30 minutes. |

---

## 3. Mathematical Critique of Universal Mean Imputation

Replacing missing values with the empirical feature mean $\bar{x}$ causes four severe distortions in healthcare AI:

1. **Variance Attenuation:**
   $$\text{Var}(\tilde{X}) = \frac{n_{\text{obs}}}{N} \text{Var}(X_{\text{obs}}) < \text{Var}(X_{\text{obs}})$$
   Mean-fill concentrates density artificially at $\bar{x}$, distorting posterior risk estimates.
2. **Regression Slope Distortion:**
   Covariances between imputed variables and clinical outcomes are attenuated towards zero, obscuring critical physiological relationships.
3. **Erasing Informative Missingness:**
   In outpatient care, the *fact* that a laboratory test was not ordered is often more informative than the test value itself (indicating the clinician judged the patient stable). Mean-fill destroys this signal.

**MIND-DM Imputation Standard:**
- Use explicit missingness indicator masks ($M_{i,t} \in \{0, 1\}$).
- Use time-decayed representations ($\Delta t$).
- Leverage tree-based native missingness pathways (e.g. LightGBM / XGBoost default split direction).
- Never impute unobserved variables with cohort means.
