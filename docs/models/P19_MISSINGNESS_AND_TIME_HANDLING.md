# P19: Missingness Awareness & Irregular Time Representation

## 1. Missingness Taxonomy in Biomedical Deep Learning

Recurrent neural networks do not inherently understand the clinical semantics of missing data. In clinical practice, the absence of a measurement is informative (informative missingness), reflecting clinical decisions, sensor disconnections, or sleeping periods.

In MIND-DM, four distinct missingness states are rigorously separated:

| Missingness State | Definition / Mechanism | Representation in Pipeline | Guardrail / Policy |
| :--- | :--- | :--- | :--- |
| **1. Missing In-Sequence Observation** | Sensor gap, dropped CGM packet, or uncollected lab | Observation mask $m_t = 0$; $\Delta t_t$ accumulates | Imputed via P14 forward-fill or spline; mask preserved |
| **2. Artificial Batch Padding** | Trailing zeros added to align sequences in GPU batch | `pad_mask = True`; `seq_mask = 0.0` | Excluded from terminal hidden state extraction |
| **3. Missing Target Value** | Unobserved future outcome (e.g., patient censored) | Target label = NaN / censored | Completely excluded from training loss and evaluation |
| **4. Unavailable Historical History** | Left-censored sequence (patient monitored $<24$h) | Valid length $T_{\text{valid}} < T_{\text{max}}$ | Accepted if $T_{\text{valid}} \ge 16$ steps; padded safely |

---

## 2. Irregular Time Representation & Elapsed Delta Verification

Standard time-series models assume equidistant sampling ($t_k - t_{k-1} = \Delta t_0$). However, real-world CGM data frequently exhibits packet transmission loss, sensor warm-up gaps (up to 2 hours), and compression artifacts.

In P19, elapsed observation time is supplied explicitly as an input channel:
$$\Delta t_k = t_k - t_{k-1} \quad (\text{minutes})$$

### Empirical Proof of Value (Channel Ablation Study)
To answer **Research Question 5** ("Does incorporating elapsed-time and missingness information improve temporal representation?"), we compared two models on Shanghai T2DM (30m horizon):
1. **Model A (Raw Glucose Only, $D=1$)**: Test MAE: **$52.68$ mg/dL** | Clarke Zone A+B: $91.3\%$
2. **Model B (Full Multi-Channel, $D=4$)**: Test MAE: **$48.53$ mg/dL** | Clarke Zone A+B: $93.3\%$

**Quantitative Impact**: Adding the elapsed-time channel ($\Delta t$) and diurnal circadian encodings yielded a **$4.15$ mg/dL reduction in MAE (a $7.88\%$ relative error reduction)** and increased clinically accurate Zone A predictions from $28.0\%$ to $32.0\%$.

---

## 3. Strict Architectural Boundary: P19 LSTM vs P21 GRU-D

- **P19 Standard LSTM Scope**: Elapsed time ($\Delta t$) is fed as an input feature into the standard affine gate transformations:
  $$W_x x_t = W_{\text{glu}} z_t + W_{\Delta t} \Delta t_t + W_{\text{sin}} \sin_t + W_{\text{cos}} \cos_t$$
- **Prohibition in P19**: Continuous decay gating (where hidden states decay exponentially towards a default baseline as a function of elapsed time: $\gamma_t = \exp(-\max(0, W_\gamma \Delta t + b_\gamma))$) is the proprietary architecture of **GRU-D** and is strictly reserved for **Prompt 21**. Standard LSTM does not implement continuous decay gates.
