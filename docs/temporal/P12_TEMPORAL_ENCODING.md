# P12: Multi-Scale Temporal Feature Encoding Specification
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Time-Series ML Engineer & Physiological Modeling Specialist*

---

## 1. Physiological Motivation: Circadian Rhythms & Dawn Phenomenon

Glucose homeostasis is strongly regulated by the neuroendocrine circadian system. Hepatic gluconeogenesis, peripheral insulin sensitivity, and counter-regulatory hormone secretion (cortisol, growth hormone, glucagon, epinephrine) exhibit pronounced 24-hour periodic cycles:
- **Dawn Phenomenon:** Between 04:00 and 08:00, endogenous cortisol and growth hormone surges induce transient hepatic insulin resistance, causing fasting hyperglycemia in diabetes patients even in the absence of carbohydrate intake.
- **Postprandial Diurnal Variation:** Identical nutritional loads elicit markedly different glycemic excursions when ingested at 08:00 (breakfast) versus 20:00 (dinner) or midnight snacks.
- **Weekly Behavioral Cycles:** Workday versus weekend schedules introduce systematic shifts in meal timing, physical activity, alcohol consumption, and medication adherence.

To enable machine learning models to capture these physiological rhythms without learning artificial step discontinuities between 23:59 and 00:00, the [`TemporalEncoder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/temporal_encoding.py) projects timestamps into continuous multi-scale sinusoidal and relative coordinate systems.

---

## 2. Mathematical Formulations of Temporal Features

### 2.1. Cyclical Time-of-Day Encodings (Circadian Cycle)
For an observation timestamp $t$, let $h_{\text{frac}}$ be the continuous fractional hour of the day:
$$h_{\text{frac}}(t) = \text{hour}(t) + \frac{\text{minute}(t)}{60.0} + \frac{\text{second}(t)}{3600.0} \in [0.0, 24.0)$$

The circadian cycle is projected onto the 2D unit circle:
$$\theta_{\text{tod}}(t) = \frac{2\pi \cdot h_{\text{frac}}(t)}{24.0}$$
$$\phi_{\sin}^{\text{tod}}(t) = \sin(\theta_{\text{tod}}(t)) \in [-1.0, 1.0]$$
$$\phi_{\cos}^{\text{tod}}(t) = \cos(\theta_{\text{tod}}(t)) \in [-1.0, 1.0]$$

**Continuity Property:**
$$\lim_{t \to 24:00^-} (\phi_{\sin}^{\text{tod}}, \phi_{\cos}^{\text{tod}}) = (0.0, 1.0) = \lim_{t \to 00:00^+} (\phi_{\sin}^{\text{tod}}, \phi_{\cos}^{\text{tod}})$$
The geometric distance between 23:55 and 00:05 is identical to the distance between 12:00 and 12:10.

### 2.2. Cyclical Day-of-Week Encodings (Weekly Behavioral Cycle)
Let $d \in \{0, 1, \dots, 6\}$ represent the day of the week (Monday = 0, Sunday = 6):
$$\theta_{\text{dow}}(t) = \frac{2\pi \cdot d(t)}{7.0}$$
$$\phi_{\sin}^{\text{dow}}(t) = \sin(\theta_{\text{dow}}(t)) \in [-1.0, 1.0]$$
$$\phi_{\cos}^{\text{dow}}(t) = \cos(\theta_{\text{dow}}(t)) \in [-1.0, 1.0]$$

### 2.3. Relative Time-to-Index Offset ($t_{\text{rel}} \le 0$)
In historical lookback sequences anchored at index time $t_0$, the physical proximity of an event to the prediction cutoff is of paramount importance:
$$t_{\text{rel}}(t) = \frac{(t - t_0)_{\text{seconds}}}{\text{Divisor}(\text{unit})}$$

**Mathematical Invariant:**
$$\forall t \in \mathcal{W}_{\text{lookback}}(t_0), \quad t_{\text{rel}}(t) \le 0.0$$
The observation immediately at the prediction cutoff has $t_{\text{rel}} = 0.0$, while historical observations become increasingly negative (e.g., $-1440.0\text{ minutes}$ for an observation 24 hours prior).

### 2.4. Log-Transformed Continuous Elapsed Interval
$$\phi_{\Delta}(\Delta t) = \log(1.0 + \max(0.0, \Delta t))$$

---

## 3. Assembled Feature Matrix Specification

For each sequence of length $K$, [`TemporalEncoder.generate_full_temporal_feature_matrix`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/temporal_encoding.py) returns a standardized 7-column feature matrix:

| Feature Name | Type | Range | Description |
| :--- | :--- | :--- | :--- |
| `delta_minutes` | `float64` | $[0, \infty)$ | Elapsed interval since previous event in minutes |
| `log_delta_minutes` | `float64` | $[0, \infty)$ | Natural log transform $\log(1 + \Delta t)$ |
| `relative_time_to_index_minutes` | `float64` | $(-\infty, 0.0]$ | Temporal offset to prediction cutoff $t_0$ |
| `sin_time_of_day` | `float64` | $[-1.0, 1.0]$ | Sinusoidal component of 24h circadian cycle |
| `cos_time_of_day` | `float64` | $[-1.0, 1.0]$ | Cosine component of 24h circadian cycle |
| `sin_day_of_week` | `float64` | $[-1.0, 1.0]$ | Sinusoidal component of 7d weekly cycle |
| `cos_day_of_week` | `float64` | $[-1.0, 1.0]$ | Cosine component of 7d weekly cycle |

### Visual Representation of Sinusoidal Phase
The phase trajectory of the cyclical time-of-day encoding across a complete 24-hour cycle is visualised in:
[`reports/figures/temporal/fig6_cyclical_time_of_day_encoding.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/temporal/fig6_cyclical_time_of_day_encoding.png).
