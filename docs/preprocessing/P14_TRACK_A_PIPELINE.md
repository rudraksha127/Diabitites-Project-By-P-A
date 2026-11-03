# MIND-DM — Prompt 14: Track A (Ambulatory CGM) Preprocessing Pipeline Specification

## 1. Scope & Objective

**Track A** encompasses continuous, ambulatory CGM telemetry from outpatient cohorts:
- **Shanghai T1DM**: 12 patients with type 1 diabetes mellitus undergoing CGM monitoring.
- **Shanghai T2DM**: 105 patients with type 2 diabetes mellitus undergoing CGM monitoring.

The objective of [`TrackAPreprocessingPipeline`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/track_a_pipeline.py) is to segment continuous irregular CGM streams into fixed lookback windows ($W = 96$ observations $\approx 24$ hours), enrich them with temporal encodings and signal quality indicators, fit transformation parameters strictly on the training partition, and export multi-format model-ready representations.

---

## 2. Disjoint Patient-Level Partitioning

To completely eliminate patient identity leakage across evaluation partitions, splitting is conducted **strictly at the patient level**:

$$\mathcal{P}_{\text{all}} = \mathcal{P}_{\text{train}} \cup \mathcal{P}_{\text{val}} \cup \mathcal{P}_{\text{test}}$$

$$\mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{val}} = \emptyset, \quad \mathcal{P}_{\text{train}} \cap \mathcal{P}_{\text{test}} = \emptyset, \quad \mathcal{P}_{\text{val}} \cap \mathcal{P}_{\text{test}} = \emptyset$$

### Partition Allocation Breakdown:
- **Shanghai T1DM Cohort ($N = 12$ patients)**:
  - **Train Split (70%)**: 8 patients (`200` observation windows generated)
  - **Validation Split (15%)**: 2 patients (`50` observation windows generated)
  - **Test Split (15%)**: 2 patients (`50` observation windows generated)
- **Shanghai T2DM Cohort ($N = 105$ patients)**:
  - **Train Split (70%)**: 73 patients (`700` observation windows generated)
  - **Validation Split (15%)**: 16 patients (`150` observation windows generated)
  - **Test Split (15%)**: 16 patients (`150` observation windows generated)

*Verification*: Disjointness is validated before artifact generation via [`PreprocessingValidator.audit_patient_split_disjointness`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/pipeline/validation.py).

---

## 3. Sliding Window Formulation & Anti-Leakage Invariant

Each sequence represents a historical retrospective lookback window anchored at prediction origin $t_0$:

$$\mathcal{W}(t_0) = \{(x_i, t_i) \mid t_0 - W \le t_i \le t_0\}$$

### Temporal Invariant Constraints:
1. **$t_i \le t_0$ for all $i$**: No observation recorded after reference timestamp $t_0$ is accessible to any feature computation or normalizer.
2. **Relative Elapsed Time**: Every observation carries a negative or zero relative offset $\tau_i = (t_i - t_0) \le 0$.
3. **No Target Leakage**: Future prediction horizon $[t_0, t_0 + H]$ is strictly sequestered for downstream evaluation in Prompt 15+; zero labels are attached to Prompt 14 model-ready artifacts.

---

## 4. Multi-Channel Feature Representation

Each temporal sequence is enriched into 6 canonical channels:
1. **Normalized Glucose ($X_{\text{scaled}}$)**: Scaled via RobustScaler fitted strictly on $\mathcal{P}_{\text{train}}$.
2. **Elapsed Delta ($\Delta t$)**: Step-to-step time delta in minutes ($\Delta t_i = t_i - t_{i-1}$).
3. **Continuous Signal Quality ($Q \in [0, 1]$)**: Confidence weight assessing sensor noise, PISA compression, and rate of change.
4. **Circadian Sine ($\sin(2\pi \cdot \text{hod} / 24)$)**: Cyclic time-of-day feature capturing insulin sensitivity diurnal oscillations.
5. **Circadian Cosine ($\cos(2\pi \cdot \text{hod} / 24)$)**: Orthogonal cyclic component.
6. **Observation Mask ($M \in \{0, 1\}$)**: 1.0 for valid sensor measurements, 0.0 for missing or unobserved grid points.

---

## 5. Model-Ready Outputs per Split

For every split (`train`, `validation`, `test`) in each Track A cohort, two complementary representations are produced:
1. **`tabular_features.parquet`**: Matrix of extracted clinical CGM metrics (mean, std, CV, TIR 70–180, TBR < 70, TAR > 180, mean quality score, missingness ratio).
2. **`sequence_tensors.npz`**: Compressed NumPy archive containing multi-model sequence batches:
   - `lstm_X`: 3D tensor $[B, W, D]$
   - `lstm_pad_mask`: 2D boolean mask $[B, W]$
   - `lstm_seq_mask`: 2D float mask $[B, W]$
   - `lstm_lengths`: 1D array of valid lengths $[B]$
   - `grud_X`, `grud_M`, `grud_Delta`, `grud_S`, `grud_Q`: GRU-D 5-tuple arrays $[B, W, 1]$
   - `trans_values`: $[B, W, 1]$
   - `trans_embeddings`: $[B, W, D_{\text{temporal}}]$
   - `trans_attention_mask`: $[B, W]$
