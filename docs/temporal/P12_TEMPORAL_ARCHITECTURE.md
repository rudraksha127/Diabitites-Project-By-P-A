# P12: Temporal Architecture & Sequence Engineering Specification
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Time-Series Research Scientist & ML Systems Architect*

---

## 1. Executive Summary & Design Rationale

In biomedical machine learning, temporal clinical data rarely conforms to the uniform, synchronous grid assumptions of traditional digital signal processing. Continuous Glucose Monitoring (CGM) and Electronic Health Records (EHR) exhibit fundamentally distinct temporal topologies:
- **Track A (High-Frequency Biosignals):** Semi-regular CGM telemetry exhibiting sensor warm-up gaps, compression artifacts, signal dropouts, and multi-day wear session boundaries.
- **Track B (Episodic Hospital Telemetry):** Irregular, event-driven sparse clinical observations, asynchronous laboratory measurements, and discrete medication order transitions.

Conventional approaches frequently force irregular biosignals into rigid grids via heuristic forward-filling, backward-filling, or spline interpolation. In clinical applications, artificial imputation creates illusory certainty, obscures physiological volatility, and introduces severe look-ahead or data leakage biases.

The **MIND-DM Temporal Sequence Engineering Architecture** adopts an irregular-native design paradigm:
1. **Raw Event Stream Preservation:** Original timestamp integrity is preserved without distortion or artificial downsampling.
2. **Explicit Time-Delta Parameterization:** Elapsed intervals between observations ($\Delta(t)$) are modeled as first-class input channels.
3. **Decoupled Observation & Mask Tensors:** Observed values ($X$) and observation indicators ($M$) are explicitly partitioned.
4. **Strict As-Of-Time Anti-Leakage Boundary:** Historical lookback windows enforce $t_{\text{event}} \le t_0 \land t_{\text{recorded}} \le t_0$, guaranteeing that no future information infiltrates prediction sequences.

```mermaid
flowchart TD
    subgraph S1["Canonical Event Inputs (Immutable)"]
        A1["Track A: Shanghai CGM Parquet<br/>data/canonical/shanghai_t1dm_canonical.parquet<br/>data/canonical/shanghai_t2dm_canonical.parquet"]
        A2["Track B: UCI-130 Inpatient Parquet<br/>data/canonical/uci_130_canonical.parquet"]
    end

    subgraph S2["Temporal Sequence Engine (src/mind_dm/data_engineering/temporal/)"]
        B1["TemporalEventSorter<br/>event_ordering.py"]
        B2["TimeDeltaCalculator<br/>time_deltas.py"]
        B3["SessionDetector<br/>session_detection.py"]
        B4["HistoricalSequenceBuilder<br/>sequence_builder.py"]
        B5["TemporalEncoder<br/>temporal_encoding.py"]
    end

    subgraph S3["Multi-Modal Representation Adapters"]
        C1["Representation A: Raw Event Stream<br/>event_stream.py"]
        C2["Representation B: Irregular Tensor (X, M, Δ, S, Q)<br/>irregular_representation.py"]
        C3["Representation C: Optional Fixed-Grid<br/>fixed_grid_adapter.py (Disabled by default)"]
        C4["Representation D: Asynchronous Tokens<br/>event_stream.py (Track B)"]
    end

    subgraph S4["Validation & Verification"]
        D1["TemporalSequenceAuditor<br/>sequence_validation.py"]
        D2["Automated Pytest Suite<br/>tests/temporal/"]
        D3["Publication Figures<br/>reports/figures/temporal/"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2 --> B3 --> B4 --> B5
    B5 --> C1
    B5 --> C2
    B5 --> C3
    B5 --> C4
    C1 & C2 & C3 & C4 --> D1
    D1 --> D2 & D3
```

---

## 2. Temporal Topologies: Track A vs Track B

The system provides dedicated pathways tailored to each track's mathematical characteristics:

| Architectural Property | Track A: Shanghai CGM (T1DM / T2DM) | Track B: UCI-130 Inpatient Encounters |
| :--- | :--- | :--- |
| **Observation Cadence** | Semi-regular nominal 15-minute grid (4 obs/hour) | Highly irregular, episodic, event-driven |
| **Lookback Window ($L$)** | Fixed historical horizon $L = 24.0$ hours ($96$ nominal steps) | Entire inpatient encounter episode ($\text{LOS} \in [1, 14]$ days) |
| **Prediction Horizon ($H$)** | Future glucose forecast ($H \in \{30, 60\}$ minutes) | Post-discharge 30-day all-cause readmission |
| **Missingness Typology** | Intermittent sensor drops, multi-hour gaps | Sporadic lab testing, asynchronous medication changes |
| **Primary Tensor Format** | Representation B: Irregular Tensor $(X, M, \Delta, S, Q)$ | Representation D: Asynchronous Clinical Event Tokens |
| **Downstream Architectures** | GRU-D, Neural ODEs, PatchTST, Time-MoE | Med-BERT, BEHRT, RETAIN, Transformer Encoders |

---

## 3. Core Software Components

All components are implemented in [`src/mind_dm/data_engineering/temporal/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal):

1. **[`TemporalEventSorter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/event_ordering.py):**
   - Implements deterministic stable sorting with secondary tie-breaking keys (`event_id`).
   - Identifies and isolates simultaneous events ($t_i = t_{i-1}$) without synthetic jitter.
2. **[`TimeDeltaCalculator`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/time_deltas.py):**
   - Computes consecutive elapsed intervals $\Delta(t) = t_i - t_{i-1} \ge 0$.
   - Computes variable-specific elapsed time $\Delta(t)_v = t_i - t_{\text{last\_observed}(v)}$.
   - Provides exact floating-point unit conversions (seconds, minutes, hours, days).
3. **[`SessionDetector`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/session_detection.py):**
   - Segments longitudinal telemetry into continuous wear sessions based on gap thresholds ($\Delta(t) \ge 24\text{h}$) and hardware lifetime limits ($14\text{ days}$).
4. **[`HistoricalSequenceBuilder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/sequence_builder.py):**
   - Slices lookback windows $[t_0 - L, t_0]$ anchored at index time $t_0$.
   - Enforces $t_{\text{event}} \le t_0 \land t_{\text{recorded}} \le t_0$ to strictly prevent data leakage.
   - Extracts sliding training windows with user-defined stride.
5. **[`VariableLengthSequenceManager`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/variable_length.py):**
   - Generates explicit padding masks ($M_{\text{pad}}$) and attention masks ($A_{\text{attn}}$).
   - Executes non-destructive tail truncation while logging full exclusion audit metadata.
   - Implements length-bucketed batch grouping to eliminate computational waste.
6. **[`TemporalEncoder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/temporal_encoding.py):**
   - Multi-scale continuous feature generator (cyclical hour-of-day, cyclical day-of-week, relative time $t - t_0 \le 0$, log1p elapsed deltas).
7. **[`EventStreamBuilder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/event_stream.py):**
   - Converts raw records into Representation A (continuous events) and Representation D (discrete clinical tokens).
8. **[`MaskedIrregularSequenceBuilder`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/irregular_representation.py):**
   - Packages irregular clinical observations into 5-tuple tensor structures $(X, M, \Delta, S, Q)$.
9. **[`FixedGridAdapter`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/fixed_grid_adapter.py):**
   - Optional, strictly non-interpolating 15-minute grid adapter with explicit unobserved masks.
10. **[`TemporalSequenceAuditor`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/sequence_validation.py):**
    - Rigorous audit engine verifying zero unexplained event loss, strict anti-leakage compliance, and chronological monotonicity.

---

## 4. Architectural Boundaries and Non-Goals

To maintain scientific integrity across the MIND-DM research programme:
- **No Value Imputation:** Missing observations are marked with binary indicators ($M=0$); values are never forward-filled, back-filled, or spline-interpolated in Prompt 12.
- **No Outlier Clipping:** Raw sensor values are preserved without subjective threshold truncation.
- **No Target Generation:** Prediction horizon targets ($Y$) and label assignment are reserved for Prompt 13.
- **Zero Raw Data Mutation:** Data in `data/raw/` and `data/canonical/` remains read-only.
