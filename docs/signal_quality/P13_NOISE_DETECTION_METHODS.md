# P13: Measurement Noise & Artefact Detection Methodologies
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Statistical Signal Processing Engineer & Biomedical Data Architect*

---

## 1. Overview of Screening Methodologies

Signal quality screening in MIND-DM utilizes interpretable, deterministic statistical signal processing algorithms designed to handle irregular time series. We explicitly avoid opaque black-box deep learning ensembles for artefact screening at this foundational stage to ensure complete clinical explainability and regulatory transparency.

---

## 2. Mathematical Formulations of Implemented Detectors

### 2.1. Time-Normalized Rate of Change (ROC)
For an irregular series of glucose observations $(t_i, x_i)$:
$$\Delta t_i = \frac{(t_i - t_{i-1})_{\text{seconds}}}{60.0} \quad [\text{minutes}]$$
$$\text{ROC}_i = \frac{x_i - x_{i-1}}{\Delta t_i} \quad [\text{mg/dL/min}]$$

- Physiological Thresholds:
  - Warning Threshold: $|\text{ROC}_i| \ge 3.5\text{ mg/dL/min}$
  - Severe Unphysiological Threshold: $|\text{ROC}_i| \ge 4.5\text{ mg/dL/min}$
- Reversal Condition for Isolated Spike/Drop:
  $$\text{Sign}(\text{ROC}_i) \ne \text{Sign}(\text{ROC}_{i+1}) \quad \land \quad |\text{ROC}_{i+1}| \ge 0.7 \times |\text{ROC}_i|$$

### 2.2. Robust Rolling Median & Hampel Identifier
Given an observation neighborhood $\mathcal{N}(i) = \{x_j \mid j \in [i-k, i+k]\}$:
$$\tilde{x}_i = \text{median}(\mathcal{N}(i))$$
$$\text{MAD}_i = \text{median}\left( \{ |x_j - \tilde{x}_i| \mid j \in \mathcal{N}(i) \} \right)$$
$$S_i = 1.4826 \times \text{MAD}_i$$
$$z_{\text{robust}, i} = \frac{|x_i - \tilde{x}_i|}{\max(S_i, 1.0)}$$

**Artefact Criterion:**
$$z_{\text{robust}, i} \ge 3.5 \quad \land \quad |x_i - \tilde{x}_i| \ge 15.0\text{ mg/dL}$$
The dual constraint prevents false alarms during ultra-stable euglycemic periods where $S_i \approx 0$.

### 2.3. Out-of-Sample Local Residuals
For window $\mathcal{N}_{\setminus \{i\}}$, fit a robust linear model $\hat{x}_j = \beta_0 + \beta_1 (t_j - t_i)$.
Evaluate residual at point $i$:
$$r_i = x_i - \hat{x}_i = x_i - \beta_0$$
Flagged when:
$$|r_i| \ge 40.0\text{ mg/dL} \quad \land \quad \frac{|r_i|}{\max(\beta_0, 40.0)} \ge 0.35$$

### 2.4. Structural Change-Point Detection (Two-Sample Shift Ratio)
Compare adjacent blocks $\mathcal{B}_{\text{pre}} = \{x_{i-w}, \dots, x_{i-1}\}$ and $\mathcal{B}_{\text{post}} = \{x_i, \dots, x_{i+w-1}\}$:
$$\Delta \mu_i = |\bar{x}_{\text{post}} - \bar{x}_{\text{pre}}|$$
$$\sigma_{\text{pooled}} = \sqrt{\frac{s_{\text{pre}}^2 + s_{\text{post}}^2}{2}}$$
$$\text{Shift Ratio}_i = \frac{\Delta \mu_i}{\max(\sigma_{\text{pooled}}, 1.0)}$$
Flagged as discontinuity when $\text{Shift Ratio} \ge 3.0$ and $\Delta \mu_i \ge 35.0\text{ mg/dL}$.

---

## 3. Comprehensive Method Comparison Matrix

| Method | Input Required | Regular Grid Needed? | Irregular Handling | Sensitivity to True Extremes | Complexity | Interpretability | Supervised Labels Needed? | Potential False Positive Risk |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Fixed Rate Threshold** | $(t, x)$ | No | Excellent ($\Delta t$ normalized) | Low (if thresholds grounded) | $O(1)$ per step | Extremely high | No | Fast meal absorption or bolus |
| **Hampel Identifier** | $(t, x)$ | No | High (symmetric window) | Moderate (mitigated by min $|x - \tilde{x}|$) | $O(k \log k)$ | Very high | No | Rapid physiological glucose surges |
| **Local Residuals** | $(t, x)$ | No | High | Low | $O(k)$ | Very high | No | Complex non-linear glycemic turns |
| **Plateau Detector** | $(t, x)$ | No | Excellent | Protected in euglycemia | $O(1)$ | High | No | Legit fasting basal stability |
| **Change-Point Detector** | $(t, x)$ | No | Good | Low | $O(w)$ | High | No | Rapid postprandial glycemic takeoff |
| **PISA Detector** | $(t, x)$ | No | Excellent | High (must protect hypo) | $O(w)$ | Very high | No | Nocturnal hypoglycemia episodes |
| **Isolation Forest** | Features | Yes / No | Requires feature engineering | High (flags rare true events) | $O(n \cdot t \cdot \log \psi)$ | Low | No | True severe hypoglycemia |
| **One-Class SVM** | Features | Yes / No | Requires feature engineering | High (flags low-density zones) | $O(n^2)$ | Low | No | Unprecedented glucose values |
| **Bayesian Signal Quality** | $(t, x, \theta)$ | Semi | Requires state-space model | Low | $O(n)$ | Moderate | Requires priors | Model misspecification |
