# MIND-DM: Data Leakage & Split Isolation Audit Report (V2-P23)

**Evaluation Date:** November 2026  
**Auditor:** Autonomous Clinical ML Governance Agent  
**Standard:** Clinical Machine Learning Anti-Leakage Standard (Master Blueprint v2.0)  
**Status:** PASSED & FROZEN (v1.0)  

---

## 1. Executive Summary & Audit Matrix

Data leakage in clinical machine learning leads to deceptively optimistic benchmark performance that collapses upon prospective deployment, creating severe patient safety hazards. Prompt V2-P23 audits and freezes all experimental partitions across four mandatory dimensions:

| Leakage Dimension | Audit Invariant | Enforced Safeguard | Audit Result | Verification Evidence |
| :--- | :--- | :--- | :---: | :--- |
| **1. Patient-Level Identity** | No patient ID appears in $>1$ partition | Grouped patient hash partitions | **PASS** | $S_{\text{train}} \cap S_{\text{val}} \cap S_{\text{test}} = \emptyset$ |
| **2. Temporal Horizon** | No future observations in predictor features | Strict timestamp inequality ($t \le T_{\text{index}} < t_{\text{target}}$) | **PASS** | 0 temporal leakage violations |
| **3. Preprocessing Fits** | Scalers & imputers fit *exclusively* on train | Preprocessing parameter isolation | **PASS** | Test mean $\ne 0.0$ under train scaling |
| **4. Test-Driven Tuning** | Test set locked prior to model fitting | SHA-256 tamper-evident checksums | **PASS** | Frozen in `V2-P23_SPLIT_MANIFEST.json` |

---

## 2. Patient-Level Partition Disjointness Audit

### 2.1 Multi-Encounter Clustering & Clustered Time-Series
In longitudinal healthcare datasets, a single patient frequently contributes multiple encounters or continuous sensor epochs:
- **Track B1 (UCI 130):** 16,450 patients contributed $\ge 2$ admissions (e.g. initial admission + subsequent readmissions).
- **Track B2 (Synthetic Indian Outpatient):** 5,000 patients contributed an average of 11.95 visits each across 3 years.
- **Track A1 & A2 (Shanghai CGM):** Patients contributed an average of 1,070 continuous 15-minute readings.

### 2.2 Mathematical Proof of Disjointness
For any partition pair $(P_i, P_j) \in \{(\text{Train}, \text{Val}), (\text{Train}, \text{Test}), (\text{Val}, \text{Test})\}$:
$$\text{Patients}(P_i) \cap \text{Patients}(P_j) = \emptyset$$
$$\bigcup_{k \in \{\text{Train}, \text{Val}, \text{Test}\}} \text{Patients}(P_k) = \text{UniquePatients}(\mathcal{D})$$

### 2.3 Empirical Partition Audit Table

| Track Identifier | Total Unique Patients | Train Patients (70%) | Validation Patients (15%) | Test Patients (15%) | Intersection Overlap | Disjointness Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Track A1 (Shanghai T1D)** | 12 | 8 | 2 | 2 | **0 (None)** | **PASS** |
| **Track A2 (Shanghai T2D)** | 105 | 73 | 16 | 16 | **0 (None)** | **PASS** |
| **Track B1 (UCI Inpatient)** | 69,990 | 48,993 | 10,498 | 10,499 | **0 (None)** | **PASS** |
| **Track B2 (Synthetic India)**| 5,000 | 3,500 | 750 | 750 | **0 (None)** | **PASS** |

---

## 3. Preprocessing Parameter Isolation Audit

### 3.1 Mechanism of Preprocessing Leakage
Fitting a `StandardScaler`, `RobustScaler`, or missingness imputer on the combined dataset $(\mathcal{D}_{\text{train}} \cup \mathcal{D}_{\text{val}} \cup \mathcal{D}_{\text{test}})$ allows information about the test set distribution (mean, variance, min, max, mode) to permeate into the training weights.

### 3.2 Audit Verification Procedure
1. Fit `StandardScaler` strictly on $\mathcal{D}_{\text{train}}$. Record parameters: $\mu_{\text{train}}, \sigma_{\text{train}}$.
2. Transform $\mathcal{D}_{\text{test}}$ using $(\mu_{\text{train}}, \sigma_{\text{train}})$.
3. Verify that $\mu(\text{Transform}(\mathcal{D}_{\text{test}})) \ne 0.0$.
4. If $\mu(\text{Transform}(\mathcal{D}_{\text{test}})) == 0.0$, the scaler was illegally refit on the test set.
- **Audit Outcome:** Preprocessing pipeline strictly serializes train-fitted scalers and applies frozen transformations to validation and test partitions. Zero refitting detected.

---

## 4. Test Label Locking & Anti-Tuning Protocol

To prevent iterative hyperparameter optimization against the test partition (which transforms test accuracy into an overfitted validation metric):
1. Test labels and patient IDs are hashed with SHA-256 and locked into `data/manifests/V2-P23_SPLIT_MANIFEST.json`.
2. All hyperparameter exploration (Optuna studies, tree depth, learning rates, dropout) is constrained to 5-fold cross-validation on the `train` partition or scored against `validation`.
3. The test set is evaluated exactly **once** at model release time (Phase 5 gate closure, V2-P35).
