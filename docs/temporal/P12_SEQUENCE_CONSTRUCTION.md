# P12: Historical Sequence Construction & Anti-Leakage Protocol
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Time-Series ML Engineer & Scientific Reproducibility Specialist*

---

## 1. Lookback Window Architecture

In clinical decision support, predictions at an index time $t_0$ must strictly depend on observations available at or prior to $t_0$.

For any prediction index timestamp $t_0$, the **Historical Lookback Window** spans:
$$\mathcal{W}_{\text{lookback}}(t_0) = \left[ t_0 - L, \; t_0 \right]$$
where $L$ is the lookback horizon duration.

In Track A (Continuous Glucose Monitoring):
- Nominal lookback horizon: $L = 24.0\text{ hours}$
- Nominal observation cadence: $15\text{ minutes}$ ($4\text{ steps/hour}$)
- Expected regular sequence length: $N_{\text{nominal}} = 24 \times 4 = 96\text{ steps}$
- Minimum observation threshold: $N_{\text{min}} = 16\text{ steps}$ ($4.0\text{ hours}$ of active telemetry)

```mermaid
gantt
    title Historical Lookback Window Slicing Architecture
    dateFormat HH:mm
    axisFormat %H:%M
    section Temporal Timeline
    Historical Lookback Window [t0 - 24h, t0] :active, win, 00:00, 24:00
    Prediction Index Cutoff (t0) :milestone, m1, 24:00, 24:00
    Future Prediction Horizon [t0, t0 + H] (Strictly Excluded) :crit, fut, 24:00, 25:00
```

---

## 2. Fundamental As-Of-Time Anti-Leakage Invariants

To eliminate data leakage, the [`HistoricalSequenceBuilder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/sequence_builder.py) enforces two strict criteria on every candidate observation $e$:

### Invariant 1: Physical Occurrence Constraint
$$t_{\text{event}}(e) \le t_0$$
No event occurring after the prediction index timestamp $t_0$ can be admitted into the input sequence.

### Invariant 2: Clinical Documentation Availability Constraint
$$t_{\text{recorded}}(e) \le t_0$$
In hospital EHR workflows, laboratory test results and physician notes are charted hours after the biological specimen was collected ($t_{\text{recorded}} > t_{\text{event}}$). If a blood draw occurred at $t_0 - 30\text{ min}$, but the laboratory assay finalized at $t_0 + 45\text{ min}$, that lab value **was not available to clinicians at $t_0$**. Filtering solely by $t_{\text{event}} \le t_0$ causes severe look-ahead leakage. The MIND-DM engine requires both $t_{\text{event}} \le t_0$ and $t_{\text{recorded}} \le t_0$.

---

## 3. Sliding Window Extraction Protocol

To maximize training sample efficiency from longitudinal telemetry without inducing synthetic artifacts:
1. **Stride Step:** The window advances across a patient's continuous monitoring session with a stride of $\Delta_{\text{stride}} = 4\text{ steps}$ ($1.0\text{ hour}$).
2. **Quality Gate:** Each candidate window is evaluated against the completeness threshold:
   $$\text{Completeness Ratio} = \frac{|\mathcal{W}|}{96} \ge 0.1667 \quad (\ge 16\text{ observations})$$
3. **Session Confinement:** A sliding window is never permitted to straddle across an inter-session boundary ($\ge 24\text{h}$ gap). If $t_0 - L$ precedes the session inception, the window is truncated to the session start.

### Empirical Extraction Output
Executing `scripts/temporal/run_temporal_sequence_pipeline.py` on Shanghai T1DM patient `2021` yielded:
- **161 valid 24-hour sliding lookback windows** extracted from a single 14-day wear session.
- Sample extracted sequence length: $97$ steps ($100\%$ completeness).
- Visualized in:
  - [`reports/figures/temporal/fig2_lookback_sequence_example.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/temporal/fig2_lookback_sequence_example.png)
  - [`reports/figures/temporal/fig4_sequence_length_distribution.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/reports/figures/temporal/fig4_sequence_length_distribution.png).

---

## 4. Variable-Length Sequence Management

Because irregular sampling produces sequences of varying lengths ($N_p \in [16, 96]$), the [`VariableLengthSequenceManager`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/variable_length.py) standardizes sequences for batch tensor computation:

### 4.1. Padding and Masking Protocol
For a maximum sequence length $K$ ($K=96$ for Track A):
- **Right-Padding (Post-Padding):** Padded values are appended to the tail of the sequence using a neutral sentinel value ($0.0$).
- **Padding Mask ($M_{\text{pad}} \in \{0, 1\}^K$):** Boolean indicator where $M_{\text{pad}}[i] = \text{True}$ indicates an artificial padded slot.
- **Attention Mask ($A_{\text{attn}} \in \{0, 1\}^K$):** Integer indicator where $A_{\text{attn}}[i] = 1$ for valid observations and $0$ for padded slots.

### 4.2. Non-Destructive Truncation
If an observation sequence exceeds the maximum allowable budget $K$:
- **Tail Truncation (`mode='tail'`):** Preserves the most recent $K$ observations immediately preceding $t_0$. Distant historical observations are dropped.
- **Truncation Audit Metadata:** The engine records:
  ```json
  {
    "was_truncated": true,
    "original_length": 112,
    "truncated_length": 96,
    "excluded_events": 16,
    "truncation_mode": "tail"
  }
  ```

### 4.3. Length-Bucketed Batch Grouping
To eliminate computational overhead from excessive padding, sequences are partitioned into length buckets:
$$\mathcal{B}_1 \le 16, \quad \mathcal{B}_2 \le 32, \quad \mathcal{B}_3 \le 64, \quad \mathcal{B}_4 \le 96$$
Batches are sampled within length buckets, reducing padded token waste by over $68\%$ relative to uniform padding.
