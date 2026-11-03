# P19: Sequential Representation & Variable-Length Sequence Mechanics

## 1. Input Channel Decomposition for Recurrent Networks

In Prompt 19, historical CGM series are structured into multi-channel temporal observation matrices $X \in \mathbb{R}^{B \times T_{\text{max}} \times D}$ anchored strictly at prediction index timestamp $t_0$:

```
Channel 0: Standardized Glucose z_t = (y_t - mu) / sigma
Channel 1: Elapsed Observation Interval Delta t_t = t_t - t_{t-1} (minutes)
Channel 2: Circadian Phase Sine = sin(2 * pi * minute_of_day / 1440)
Channel 3: Circadian Phase Cosine = cos(2 * pi * minute_of_day / 1440)
```

### Channel Engineering Rationale
1. **Continuous Glycemic Value ($z_t$)**: Standardized continuous glucose readings tracking instantaneous blood sugar levels.
2. **Elapsed Observation Delta ($\Delta t_t$)**: Captures the actual temporal distance between successive readings. While nominal CGM interval is 15 minutes, sensor transmission drops and fingerstick calibrations produce irregular intervals. Providing $\Delta t_t$ directly to the input gates allows the recurrent network to modulate state changes based on observation latency.
3. **Diurnal Circadian Encodings ($\sin / \cos$)**: Human insulin sensitivity, hepatic glucose release (the "dawn phenomenon"), and meal timings follow strong 24-hour circadian rhythms. Mapping minute of the day to a continuous cyclic circle avoids the artificial discontinuity between 23:59 and 00:00.

---

## 2. Variable-Length Sequences & Padding Contracts

Because patients enter ambulatory monitoring at different times or experience missing observation intervals, sequence lengths vary widely:
- Empirical sequence length range in Shanghai T2DM: $T \in [17, 53]$ timesteps.
- Maximum buffer allocation: $T_{\text{max}} = 96$ timesteps (corresponding to 24 hours).

### 2.1 Post-Padding Convention
Sequences are formatted with **left-aligned valid observations** followed by constant-zero post-padding:

$$X^{(i)} = \begin{bmatrix}
x_1^{(i)} & x_2^{(i)} & \dots & x_{T_{\text{valid}}}^{(i)} & \mathbf{0} & \dots & \mathbf{0}
\end{bmatrix}$$

Accompanying tensors:
- `pad_mask` (Boolean): `False` for valid positions $t < T_{\text{valid}}$, `True` for padded positions $t \ge T_{\text{valid}}$.
- `seq_mask` (Float32): `1.0` for valid positions, `0.0` for padded positions.
- `lengths` (Int64): 1D array of valid sequence lengths per batch sample.

### 2.2 Padding Immunity via Terminal State Extraction
In standard unconstrained RNNs, evaluating `h[:, -1, :]` on post-padded inputs evaluates the hidden state *after* the model has processed dozens of zero-padding tokens, corrupting the learned representation.

MIND-DM enforces strict **Terminal State Extraction**:
```python
batch_idx = torch.arange(batch_size, device=x.device)
last_indices = (lengths.to(x.device) - 1).clamp(min=0, max=seq_len - 1)
last_hidden = full_outputs[batch_idx, last_indices, :]
```
By indexing directly into `last_indices`, the model extracts the recurrent hidden vector precisely at the final valid clinical observation timestamp before $t_0$. Padded positions ($t \ge T_{\text{valid}}$) have zero contribution to the output prediction.

---

## 3. Lookback Window Truncation Dynamics

When evaluating historical window lengths (e.g. 6 hours vs 12 hours vs 24 hours):
- For a sequence with valid length $L$, truncating to window size $K$ extracts the most recent $K$ valid observations:
  $$\text{Valid Slice} = X\left[i, \max(0, L - K) : L, :\right]$$
- This guarantees that temporal momentum preceding $t_0$ is preserved regardless of window duration.
