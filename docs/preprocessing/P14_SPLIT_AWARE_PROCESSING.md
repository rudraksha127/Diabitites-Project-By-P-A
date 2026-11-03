# MIND-DM — Prompt 14: Split-Aware Processing & Anti-Leakage Protocol

## 1. The Anti-Leakage Imperative in Healthcare AI

Information leakage is the foremost reason healthcare machine learning models fail in clinical validation despite reporting near-perfect retrospective performance. 

Information leakage occurs primarily through three pathways:
1. **Patient Overlap Leakage**: Placing records from the same patient across both training and evaluation splits, allowing algorithms to memorize unique patient baselines (e.g., specific HbA1c, recurring medical history) rather than generalizable pathophysiology.
2. **Distribution / Preprocessing Snooping**: Computing normalization parameters (e.g., mean, variance, IQR, category vocabularies) across the entire dataset prior to splitting, leaking test-set statistics into training features.
3. **Temporal Look-Ahead Leakage**: Incorporating future measurements, downstream clinical interventions, or future outcomes into retrospective lookback feature windows ($t > t_0$).

The MIND-DM Prompt 14 architecture rigorously eliminates all three failure modes.

---

## 2. Mathematical Formalization of Anti-Leakage Invariants

### Invariant 1: Disjoint Patient Partitioning
Let $\mathcal{P} = \{p_1, p_2, \dots, p_N\}$ be the set of all unique patients. The partition $\{\mathcal{P}_{\text{train}}, \mathcal{P}_{\text{val}}, \mathcal{P}_{\text{test}}\}$ satisfies:

$$\mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{val}} = \emptyset \quad \wedge \quad \mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{test}} = \emptyset \quad \wedge \quad \mathcal{P}_{\text{val}} \cap \mathcal{P}_{\text{test}} = \emptyset$$

### Invariant 2: Inpatient Grouped Split Preservation
Let $\mathcal{E}$ be the set of clinical encounters, with mapping $\pi: \mathcal{E} \to \mathcal{P}$. The partition $\{\mathcal{E}_{\text{train}}, \mathcal{E}_{\text{val}}, \mathcal{E}_{\text{test}}\}$ satisfies:

$$\forall e \in \mathcal{E}, \quad \pi(e) \in \mathcal{P}_S \iff e \in \mathcal{E}_S \quad \text{for } S \in \{\text{train}, \text{validation}, \text{test}\}$$

No patient possesses admissions assigned to multiple partitions.

### Invariant 3: Train-Only Transformer Parameter Fitting
Let $\mathcal{T}$ be a transformer or normalizer parameterized by $\mathbf{\theta}$. The parameter vector $\mathbf{\theta}^*$ is computed **strictly and solely** over $\mathcal{D}_{\text{train}}$:

$$\mathbf{\theta}^* = \mathbf{\Theta}(\mathcal{D}_{\text{train}})$$

The transformation applied to any evaluation partition $\mathcal{D}_{\text{eval}}$ ($S_{\text{val}}$ or $S_{\text{test}}$) is:

$$\mathcal{D}_{\text{eval}}^{\text{trans}} = \mathcal{T}(\mathcal{D}_{\text{eval}}; \mathbf{\theta}^*)$$

At no point are statistics from $\mathcal{D}_{\text{val}}$ or $\mathcal{D}_{\text{test}}$ queried or updated into $\mathbf{\theta}^*$.

### Invariant 4: Strict Temporal Causal Horizon
For any sequence window $\mathcal{W}$ anchored at prediction origin $t_0$:

$$\forall (x_i, t_i) \in \mathcal{W}, \quad t_i \le t_0 \quad \wedge \quad \tau_i = (t_i - t_0) \le 0$$

Zero post-index observations ($t_i > t_0$) or future prediction target labels exist in Prompt 14 artifacts.

---

## 3. Automated Validation & Pre-Commit Audit

Before any model-ready dataset is committed or exported, [`PreprocessingValidator`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/validation.py) conducts automated audits:
- **Disjointness Audit**: `audit_patient_split_disjointness` scans the patient split mapping and throws `ValueError` if an overlap is found.
- **Leakage Audit**: `audit_temporal_anti_leakage` validates that maximum relative time across all extracted windows satisfies $\tau \le 0.0$.
- **Tensor Shape & Rank Verification**: `audit_tensor_shapes` confirms batch dimensions match manifest sequence counts.
