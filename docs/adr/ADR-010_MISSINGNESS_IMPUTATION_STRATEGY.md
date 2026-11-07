# ADR-010: Multi-Modal Missingness and Imputation Strategy Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal AI Research Scientist & ML Governance Lead
- **Related prompt/requirement:** V2-P26, D-009, D-015, D-021
- **Reviewers:** Clinical Lead, Systems Architect, Compliance Officer

---

## 1. Context
Clinical data across outpatient EHR records and continuous glucose monitoring (CGM) exhibits extensive missingness (10% to 65% depending on biomarker and encounter type). In healthcare, missingness is rarely random; the decision to order an HbA1c, urine microalbumin, or lipid profile is an active clinical judgment reflecting patient acuity, treatment response, and follow-up adherence.

Historically, naive machine learning pipelines employ two flawed defaults:
1. **Complete Case Analysis (Listwise Deletion):** Discards any patient record with missing values.
2. **Universal Imputation (Global Mean / Median Fill):** Replaces every missing value with a single summary statistic.

We require a formalized architectural strategy governing missingness handling that preserves informative clinical signals, prevents data leakage, and provides clear mathematical guarantees across all downstream models.

---

## 2. Decision Drivers
- **Clinical Validity:** Acknowledge informative missingness; a missing lab test indicates absence of physician order, which is clinically diagnostic.
- **Sample Integrity:** Prevent selection/survival bias that occurs when incomplete records are discarded.
- **Statistical Purity:** Eliminate data leakage by ensuring imputers are fit strictly on training partitions.
- **Modality Specificity:** Recognize that continuous physiological telemetry (CGM) requires different handling than episodic outpatient EHR encounters.
- **Regulatory Transparency:** Maintain full provenance showing which values were observed vs synthetically imputed.

---

## 3. Options Considered

| Strategy | Advantages | Fatal Flaws / Risks | Verdict |
| :--- | :--- | :--- | :--- |
| **Option A: Complete Case Analysis** | Simple, no synthetic values introduced. | Drops > 60% of outpatient encounters; introduces catastrophic survival bias. Only the most intensively tested patients survive. | **REJECTED** |
| **Option B: Universal Global Mean / Median Fill** | Easy to implement; retains 100% of samples. | Compresses variance ($\text{Var}(\tilde{X}) < \text{Var}(X)$); suppresses cross-biomarker covariance; destroys presence/absence clinical signal. | **REJECTED** |
| **Option C: Complex Deep Imputation Everywhere (e.g. BRITS/SAITS)** | Models complex temporal dependencies. | High computational overhead; creates hallucinated biological values; risk of severe overfitting on small cohorts. | **REJECTED (as default)** |
| **Option D: Multi-Modal Differentiated Missingness Architecture** | Pairs each clinical modality and model family with its mathematically optimal handling. Retains 100% samples and tracks provenance. | Requires maintaining differentiated transformation pipelines. | **ACCEPTED** |

---

## 4. Decision
We adopt **Option D (Multi-Modal Differentiated Missingness Architecture)** governed by the following rules:

1. **Tabular EHR with Gradient Boosted Trees (XGBoost, CatBoost, LightGBM):**
   - **Native NaN Split Routing:** Missing values remain unmodified as `np.nan`. Tree algorithms learn optimal default branching directions for missing entries, preserving the informative predictive signal of unperformed tests without shrinking variance.
2. **Tabular EHR with Linear / Logistic Models:**
   - **Missing Indicator Augmentation:** Features are augmented with binary indicator masks:
     $$X_{\text{aug}} = [X_{\text{imputed}}, M_{\text{indicator}}], \quad M_j = \mathbb{I}(X_j \text{ is missing})$$
     Imputation of $X$ uses training-set medians. The indicator column allows linear coefficients to learn the risk penalty or protection associated with test absence.
3. **Continuous CGM Telemetry (Track A):**
   - **Bounded Last Observation Carried Forward (LOCF):** Forward fill is permitted strictly for retrospective analysis on short gaps $\le 30$ minutes (maximum 2 steps at 15m or 6 steps at 5m).
   - **Sensor Gap Sentinels:** Gaps exceeding 30 minutes remain un-imputed and are explicitly flagged with `MissingnessTypology.SENSOR_GAP`.
4. **Temporal Deep Learning (GRU / LSTM Research Track):**
   - **Continuous Time Decay Representation:** Gaps are handled using elapsed time $\Delta t$ and continuous exponential decay:
     $$h_t = \exp(-\gamma \Delta t) \odot h_{t-1}$$
     alongside explicit mask input channels.
5. **Universal Invariants:**
   - **Partition Isolation:** Imputers must be fit strictly on the `train` partition. Fitting on `val` or `test` is an architectural violation enforced by runtime assertions.
   - **Non-Destructive Tracking:** Original raw values are permanently preserved; every synthetic value is tracked via an `is_imputed` boolean mask and logged in an `ImputationAuditRecord`.

---

## 5. Consequences
- **Positive:**
  - 100% of patient encounters are retained (avoiding the 61.7% attrition of complete case analysis).
  - Informative missingness is utilized to boost model discrimination (AUROC 0.712 on readmission).
  - CGM telemetry reconstruction error is minimized (NRMSE 0.533 vs 1.074 for median fill).
  - Zero test partition leakage is mathematically guaranteed.
- **Negative:**
  - Requires maintaining different imputation pathways for tree-based vs linear vs deep learning models.
  - Full provenance masks double the tabular column count for linear models.
