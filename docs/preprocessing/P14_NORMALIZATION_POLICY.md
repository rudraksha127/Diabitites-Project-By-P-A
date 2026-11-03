# MIND-DM — Prompt 14: Split-Aware Normalization & Encoding Policy

## 1. Normalization Philosophy & Clinical Interpretability

In physiological modeling, clinical values possess real-world biophysical units (e.g., blood glucose in mg/dL, laboratory tests in mmol/L). Normalization is necessary for stable gradient descent in deep architectures, but must satisfy two absolute constraints:
1. **Mathematical Invertibility**: All normalized features must be losslessly invertible back into standard clinical units for clinical decision support and physician review.
2. **Clinical Extreme Preservation**: Life-threatening metabolic excursions (severe hypoglycemia $< 54$ mg/dL, diabetic ketoacidosis $> 400$ mg/dL) must never be clipped, suppressed, or distorted by inappropriate normalization bounds.

---

## 2. Mathematical Scaling Specifications

Implemented in [`SplitAwareScaler`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalization/scaling.py):

### 2.1 Robust Scaling (Track A Primary for Glucose)
Because continuous glucose telemetry exhibits skewness, postprandial surges, and heavy tails, the **RobustScaler** is the primary normalizer for Track A:

$$z = \frac{x - \text{median}(X_{\text{train}})}{\text{IQR}(X_{\text{train}})}, \quad \text{IQR} = Q_{75}(X_{\text{train}}) - Q_{25}(X_{\text{train}})$$

- **Inversion**: $\hat{x} = z \cdot \text{IQR}(X_{\text{train}}) + \text{median}(X_{\text{train}})$
- **Advantage**: Outlier resistance without mutative clipping of critical physiological peaks.

### 2.2 Standard Z-Score Scaling (Track B Numerics)
For normally distributed demographic counts and laboratory quantities:

$$z = \frac{x - \mu(X_{\text{train}})}{\sigma(X_{\text{train}})}$$

- **Inversion**: $\hat{x} = z \cdot \sigma(X_{\text{train}}) + \mu(X_{\text{train}})$

### 2.3 Log-Transformed Time Deltas ($\Delta t$)
Because elapsed time deltas span multiple orders of magnitude (e.g., from 5 minutes between CGM readings to hours across sensor dropouts):

$$\Delta_{\text{norm}} = \text{StandardScaler}\Big(\ln\big(1 + \max(0, \Delta t)\big)\Big)$$

---

## 3. Categorical Encoding & Vocabulary Isolation

Implemented in [`SplitAwareCategoricalEncoder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/normalization/encoders.py):

### Invariants:
1. **Training Split Vocabulary**: Categorical vocabularies are derived solely from training records ($S_{\text{train}}$).
2. **Deterministic Out-of-Vocabulary Handling**: Index 0 is permanently reserved for the out-of-vocabulary sentinel `<UNKNOWN>`.
3. **One-Hot Representation**:
   $$E(c) = \begin{cases} \mathbf{e}_{k} & \text{if } c \in V_{\text{train}} \text{ with index } k \\ \mathbf{e}_{0} & \text{if } c \notin V_{\text{train}} \text{ (unknown category)} \end{cases}$$
4. **Zero Crashing**: Encountering rare ICD-9 diagnostic codes, unfamiliar medication names, or novel clinical specialties in validation or test splits maps gracefully to `<UNKNOWN>` without throwing exceptions.
