# P12: Irregular Time-Series Handling & Mathematical Foundations
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Time-Series Research Scientist & Temporal Representation Specialist*

---

## 1. Problem Formulation: The Irregular Sampling Dilemma

In clinical diabetes management, patient physiological states evolve continuously in real time:
$$x(t) \in \mathbb{R}^D, \quad t \in [0, T]$$

However, clinical measurement devices and hospital workflows record state observations only at discrete, irregular observation times:
$$\mathcal{T} = \{t_1, t_2, \dots, t_N\}, \quad 0 \le t_1 < t_2 < \dots < t_N \le T$$

The elapsed duration between consecutive measurements varies continuously:
$$\Delta t_i = t_i - t_{i-1} > 0$$

### Why Naive Grid Discretization Fails

Standard deep learning sequence architectures (vanilla LSTM, standard RNN, vanilla 1D CNN) assume a constant sampling interval:
$$\Delta t_i = \delta \quad \forall i$$

Applying these architectures directly to irregular time series without temporal parameterization introduces catastrophic systematic biases:
1. **Velocity Distortion:** A glucose jump of $+30\text{ mg/dL}$ across 15 minutes indicates rapid postprandial glycemic surge ($+2.0\text{ mg/dL/min}$). The same $+30\text{ mg/dL}$ jump across 180 minutes indicates slow drift ($+0.167\text{ mg/dL/min}$). A model oblivious to $\Delta t$ treats these identically.
2. **Artificial Memory Distortion:** In a recurrence $h_t = f(h_{t-1}, x_t)$, hidden state persistence assumes uniform temporal decay. A hidden state representing an insulin bolus should attenuate substantially over 4 hours, but remain active over 15 minutes.
3. **Artifacts of Heuristic Imputation:** Forward-filling ($x_t = x_{t_{\text{prev}}}$) implies zero physiological rate of change, concealing post-hypoglycemic rebound or glycemic crashes. Spline or linear interpolation assumes future knowledge, causing look-ahead leakage.

---

## 2. Mathematical Formulations for Continuous-Time Modeling

The MIND-DM architecture models continuous-time dynamics directly through four complementary formalisms:

### 2.1. Exponential Hidden State Temporal Decay (GRU-D Formalism)
Following Che et al. (2018), temporal decay rates $\gamma_t \in (0, 1]^D$ are learned dynamically from the elapsed interval $\Delta t$:
$$\gamma_t = \exp\left( -\max\left(0, W_\gamma \Delta t + b_\gamma\right) \right)$$

The historical hidden state decays toward zero (or a steady-state physiological baseline) as the observation gap expands:
$$\hat{h}_{t-1} = \gamma_t \odot h_{t-1}$$

Similarly, unobserved input features decay toward empirical cohort means:
$$\hat{x}_t^{(d)} = m_t^{(d)} x_t^{(d)} + (1 - m_t^{(d)}) \left[ \gamma_{x, t}^{(d)} x_{t'}^{(d)} + (1 - \gamma_{x, t}^{(d)}) \tilde{x}^{(d)} \right]$$
where $m_t^{(d)} \in \{0, 1\}$ is the observation indicator, and $x_{t'}^{(d)}$ is the last observed value of feature $d$.

### 2.2. Neural Ordinary Differential Equations (Neural ODEs)
For continuous latent trajectories between irregular observation times, the latent state evolves according to a parameterized differential equation:
$$\frac{d h(t)}{dt} = f_\theta(h(t), t), \quad t \in [t_{i-1}, t_i]$$

The hidden state at the arrival of new event $t_i$ is computed via an ODE solver:
$$h(t_i^-) = h(t_{i-1}) + \int_{t_{i-1}}^{t_i} f_\theta(h(s), s) \, ds$$

Upon observation arrival at $t_i$, the state is updated via a discrete recurrent cell:
$$h(t_i) = \text{RNNUpdate}\left(h(t_i^-), x_i, m_i\right)$$

### 2.3. Continuous Multi-Head Self-Attention with Relative Temporal Encodings
In Transformer-based architectures, position index embeddings $p \in \{1, 2, \dots, N\}$ are replaced by continuous temporal kernel representations:
$$\text{Attention}(Q, K, V) = \text{softmax}\left( \frac{Q K^T}{\sqrt{d_k}} + \Phi(\Delta t) \right) V$$
where $\Phi(\Delta t)$ computes continuous sinusoidal or RBF projections of the pairwise temporal distance $|t_i - t_j|$.

---

## 3. Empirical Interval Distributions in MIND-DM Cohorts

Empirical profiling of canonical datasets reveals distinct temporal patterns:

```
Track A (Shanghai CGM - Nominal 15-min cadence):
├── Modal interval: Exactly 15.0 minutes (regular wear periods)
├── Micro-delays: 16-25 minutes (sensor compression, calibration delay)
├── Sensor dropouts: 30-105 minutes (intermittent wireless loss)
└── Inter-session gaps: >24.0 hours (sensor replacement / clinic visits)

Track B (UCI-130 Inpatient Encounters - Event-driven cadence):
├── Observation frequency: Clustered around admission and physician rounds
├── Elapsed interval range: 1.0 day to 14.0 days
└── Multi-event clustering: Multiple laboratory panels ordered simultaneously at t_round
```

### Empirical Summary Table
| Metric | Shanghai T1DM | Shanghai T2DM | UCI-130 Encounters |
| :--- | :--- | :--- | :--- |
| **Total Event Records** | 15,695 | 112,287 | 101,766 |
| **Unique Patients** | 12 | 100 | 71,518 |
| **Nominal Interval** | 15.0 min | 15.0 min | Asynchronous (days) |
| **Mean Consecutive $\Delta t$** | 53.03 min | 46.28 min | Variable |
| **Simultaneous Events ($t_i = t_{i-1}$)** | 0 (strictly sequential) | 0 (strictly sequential) | Clustered at encounter level |
| **Continuous Sessions Detected** | 16 | 109 | 71,518 patients |

The empirical distribution of sampling intervals is visualised in:
[`reports/figures/temporal/fig1_sampling_interval_distribution.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/temporal/fig1_sampling_interval_distribution.png).
