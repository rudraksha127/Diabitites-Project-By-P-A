# MIND-DM — Prompt 15: Track A (Ambulatory CGM) Prediction Targets Specification

## 1. Overview & Cohort Context

**Track A** addresses time-series intelligence over continuous glucose monitoring (CGM) streams in ambulatory outpatient cohorts:
- **Shanghai T1DM Cohort**: 12 patients with Type 1 Diabetes Mellitus.
- **Shanghai T2DM Cohort**: 105 patients with Type 2 Diabetes Mellitus.

All prediction indices $t_0$ represent the terminus of a 24-hour retrospective lookback window ($W = 96$ observations on a 15-minute sampling grid). Targets are evaluated strictly over prospective observation windows $t > t_0$.

---

## 2. Target Specifications by Task

### 2.1 Task A1: Future Glucose Value Regression
- **Prediction Target**: Continuous subcutaneous glucose concentration $G(t_0 + \Delta t)$ in mg/dL.
- **Horizons & Tolerances**:
  - $\Delta t = 15$ minutes (Allowed tolerance: $\pm 5.0$ minutes)
  - $\Delta t = 30$ minutes (Allowed tolerance: $\pm 5.0$ minutes)
  - $\Delta t = 60$ minutes (Allowed tolerance: $\pm 7.5$ minutes)
- **Selection Policy**: If multiple readings fall within the tolerance window, the measurement closest to ideal timestamp $t_0 + \Delta t$ is selected.
- **Strict Non-Interpolation Guarantee**: If no reading exists within $[t_0 + \Delta t - \delta, t_0 + \Delta t + \delta]$, the target is recorded as `NaN` with status `INSUFFICIENT_OBSERVATION` or `CENSORED`. **No interpolation or synthetic imputation is ever applied to ground-truth targets.**

### 2.2 Task A2: Multi-Step Trajectory Forecasting
- **Prediction Target**: 4-dimensional vector of future glucose readings:
  $$\mathbf{y}_{\text{trajectory}} = \big[ G(t_0 + 15\text{m}), G(t_0 + 30\text{m}), G(t_0 + 45\text{m}), G(t_0 + 60\text{m}) \big] \in \mathbb{R}^4$$
- **Completeness Invariant**: If any of the 4 steps is missing beyond tolerance, the trajectory is flagged as incomplete (`is_complete = False`).

### 2.3 Task A3: Hypoglycemia Event Prediction
Evaluated over prospective monitoring windows $(t_0, t_0 + 30\text{m}]$ and $(t_0, t_0 + 60\text{m}]$:
- **Level 1 Event Indicator**: At least one reading $54.0 \le G < 70.0$ mg/dL.
- **Level 2 Event Indicator**: At least one reading $G < 54.0$ mg/dL.
- **Sustained Event Indicator**: $\ge 2$ consecutive readings $\ge 30$ minutes below the respective threshold.
- **Level 3 Severe Event**: Formally **`BLOCKED`**; requires documented third-party clinical assistance.

### 2.4 Task A4: Hyperglycemia Event Prediction
Evaluated over prospective monitoring windows $(t_0, t_0 + 30\text{m}]$ and $(t_0, t_0 + 60\text{m}]$:
- **Level 1 Above Range**: At least one reading $G > 180.0$ mg/dL.
- **Level 2 Markedly Elevated**: At least one reading $G > 250.0$ mg/dL.
- **Sustained Event Indicator**: $\ge 2$ consecutive readings $\ge 30$ minutes above threshold.

### 2.5 Task A5: Prospective CGM Summary Outcomes
Evaluated over 2-hour and 4-hour post-index observation windows:
- **Time In Range (TIR)**: Percentage of future readings in $[70.0, 180.0]$ mg/dL.
- **Time Below Range (TBR)**: Percentage of future readings $< 70.0$ mg/dL.
- **Time Above Range (TAR)**: Percentage of future readings $> 180.0$ mg/dL.
- **Glycemic CV**: $(\sigma / \mu) \times 100\%$.
- **Coverage Gate**: Valid observations must constitute $\ge 70\%$ of expected readings in the window; otherwise, target is rejected as `INSUFFICIENT_OBSERVATION`.

---

## 3. Empirical Class Distributions & Prevalence

Derived from [`data/model_ready/labels_manifest.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/labels_manifest.json):

### Shanghai T1DM Cohort ($N = 300$ Windows)
| Split | Windows | Hypo 60m Positives (%) | Hyper 60m Positives (%) | Mean Glucose (mg/dL) |
| :--- | :--- | :--- | :--- | :--- |
| **Train** | 200 | 13 (6.5%) | 87 (43.5%) | 158.4 |
| **Validation** | 50 | 0 (0.0%) | 26 (52.0%) | 165.2 |
| **Test** | 50 | 6 (12.0%) | 18 (36.0%) | 149.8 |

### Shanghai T2DM Cohort ($N = 1,000$ Windows)
| Split | Windows | Hypo 60m Positives (%) | Hyper 60m Positives (%) | Mean Glucose (mg/dL) |
| :--- | :--- | :--- | :--- | :--- |
| **Train** | 700 | 11 (1.57%) | 266 (38.0%) | 148.9 |
| **Validation** | 150 | 17 (11.33%) | 24 (16.0%) | 132.4 |
| **Test** | 150 | 4 (2.67%) | 62 (41.33%) | 156.1 |
