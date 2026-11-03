# MIND-DM — Prompt 14: Track B (Inpatient EHR) Preprocessing Pipeline Specification

## 1. Scope & Cohort Definition

**Track B** focuses on episodic, acute inpatient hospitalization encounters derived from:
- **UCI 130-US Hospitals (1999–2008)**: High-dimensional electronic health record cohort of diabetic patients across 130 clinical centers.

The [`TrackBPreprocessingPipeline`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/track_b_pipeline.py) enforces clinical eligibility, handles high cardinality administrative codes, maintains zero-leakage patient grouping, and transforms heterogeneous demographic and therapeutic attributes into model-ready feature matrices.

---

## 2. Clinical Eligibility & Inpatient Filtering

In alignment with P01 clinical definitions and P08 cohort criteria, raw hospitalizations undergo structured eligibility screening:

1. **Encounter Type**: Acute inpatient hospitalizations only (`ENCOUNTER_EPISODE`).
2. **Length of Stay Filtering**: Encounters must satisfy $1 \le \text{length\_of\_stay\_days} \le 14$. Prolonged hospitalizations exceeding 14 days represent extreme atypical outliers with distinct physiological trajectories.
3. **Information Loss Accountability**: Every encounter filtered by length-of-stay bounds is logged in [`DatasetLineageRecord`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/lineage.py).

---

## 3. Patient-Grouped Partitioning (Zero-Leakage Guarantee)

Inpatient cohorts feature frequent repeat hospitalizations where a single patient possesses multiple distinct encounter IDs. Random splitting at the encounter level leaks patient-specific baselines, chronic comorbidities, and familial profiles across splits.

### Grouped Split Formulation:
Let $\mathcal{E}$ be the set of eligible encounters, and let $\pi: \mathcal{E} \to \mathcal{P}$ map each encounter $e$ to its corresponding patient identifier $p = \pi(e)$.

$$\mathcal{P} = \mathcal{P}_{\text{train}} \cup \mathcal{P}_{\text{val}} \cup \mathcal{P}_{\text{test}}, \quad \mathcal{P}_a \cap \mathcal{P}_b = \emptyset \quad \forall a \ne b$$

For every partition $S \in \{\text{train}, \text{validation}, \text{test}\}$:

$$e \in \mathcal{E}_S \iff \pi(e) \in \mathcal{P}_S$$

### Grouped Partition Statistics (2,000 Sample Limit Run):
- **Total Initial Encounters**: 2,000
- **Eligible Encounters ($1 \le \text{LOS} \le 14$)**: 2,000 (100% compliant)
- **Train Split (70%)**: 1,402 encounters across 1,189 unique patients
- **Validation Split (15%)**: 304 encounters across 255 unique patients
- **Test Split (15%)**: 294 encounters across 255 unique patients
- **Patient Intersection**: $\mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{val}} = \emptyset$, $\mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{test}} = \emptyset$, $\mathcal{P}_{\text{val}} \cap \mathcal{P}_{\text{test}} = \emptyset$.

---

## 4. Feature Engineering & Split-Aware Transformation

The feature matrix is produced by [`TabularMLAdapter.transform_track_b_tabular`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/adapters/tabular_ml.py) and [`TrackBFittedTransformers`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalization/fitted_transformers.py):

### 1. Numeric Feature Scaling & Missingness Indicator Generation:
For each numeric variable (e.g., `length_of_stay_days`, `num_lab_procedures`, `num_procedures`, `num_medications`, `number_diagnoses`):
- Transformed via `StandardScaler` fitted strictly on $\mathcal{E}_{\text{train}}$:
  $$z = \frac{x - \mu_{\text{train}}}{\sigma_{\text{train}}}$$
- Augmented with a dedicated binary missingness indicator column:
  $$m_{\text{numeric}} = \begin{cases} 1.0 & \text{if } x \text{ is NaN} \\ 0.0 & \text{otherwise} \end{cases}$$

### 2. Categorical One-Hot Encoding with Out-Of-Vocabulary Support:
For demographic, diagnostic, and medication attributes (`race`, `gender`, `age_bracket`, `admission_type_id`, `discharge_disposition_id`, `admission_source_id`, `diabetes_med`, `change`):
- Fitted on $\mathcal{E}_{\text{train}}$ categories using [`SplitAwareCategoricalEncoder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalization/encoders.py).
- Category `<UNKNOWN>` is assigned index 0. Any unseen categories encountered during validation or test inference map to index 0, guaranteeing zero crash probability.

### Total Output Dimension:
- **70 Dense Tabular Features** per encounter record.

---

## 5. Model-Ready Artifact Outputs

Stored under [`data/model_ready/track_b/uci_130/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/track_b/uci_130/):
- `train/tabular_encounters.parquet`: 1,402 encounters $\times$ 70 columns (SHA-256 verified)
- `validation/tabular_encounters.parquet`: 304 encounters $\times$ 70 columns (SHA-256 verified)
- `test/tabular_encounters.parquet`: 294 encounters $\times$ 70 columns (SHA-256 verified)
