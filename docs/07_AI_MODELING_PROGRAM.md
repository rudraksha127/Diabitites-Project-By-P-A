# MIND-DM: AI Modeling Program & Algorithmic Architecture (DOC-07)

**Frameworks:** PyTorch 2.x, scikit-learn, XGBoost, CatBoost, LightGBM  
**Audited Standards:** STROBE-ML, TRIPOD+AI, and CDSCO/FDA Non-Device CDS Guidelines  
**Model Registry:** `backend/src/mind_dm/models/`, `backend/src/mind_dm/training/`  
**Production Verdict:** Calibrated Gradient Boosted Trees (Primary) | Recurrent Deep Networks (Research Benchmark)  

---

## 1. Algorithmic Hierarchy & Modeling Taxonomy

The MIND-DM predictive engine evaluates a continuum of mathematical models ranging from naive statistical baselines to multi-gate deep recurrent networks:

```mermaid
flowchart TD
    subgraph LEVEL_1["Level 1: Statistical & Clinical Baselines"]
        M1["Persistence (LOCF)"]
        M2["Linear Trend Extrapolation"]
        M3["Autoregressive AR-4"]
        M4["Regularized Logistic / Ridge"]
    end

    subgraph LEVEL_2["Level 2: Gradient Boosted Decision Trees (Production)"]
        M5["XGBoost Regressor (Lag Features + Native NaN)"]
        M6["CatBoost Classifier (Target Imbalance + Categorical)"]
        M7["LightGBM Classifier (Histogram Splitting)"]
    end

    subgraph LEVEL_3["Level 3: Deep Recurrent Temporal Networks (Research)"]
        M8["Unidirectional LSTM (4-Gate)"]
        M9["Unidirectional GRU (3-Gate)"]
        M10["Continuous Time-Decay GRU-D (Delta-t + Mask)"]
    end

    LEVEL_1 -->|"Benchmark Comparison"| LEVEL_2
    LEVEL_2 -->|"Promotion Gate Pass"| PROD["CLINICAL PRODUCTION CDS"]
    LEVEL_3 -->|"Latency/Calibration Audit"| RES["RESEARCH REFERENCE ASSET"]
```

---

## 2. Statistical Baselines Formulation

Before adopting complex machine learning, MIND-DM establishes rigorous statistical baselines on the frozen `train` partition:

### 2.1 Persistence Floor (LOCF)
Assumes absolute physiological inertia over the 60-minute prediction horizon:

$$\hat{y}_{t+60} = y_t$$

- *Performance:* $\text{RMSE} = 24.12\text{ mg/dL}$, $\text{MAE} = 16.85\text{ mg/dL}$, Clarke Zone A = $78.4\%$.
- *Clinical Failure Mode:* Inevitably fails to anticipate glycemic inflection points following carbohydrate ingestion or insulin delivery.

### 2.2 Autoregressive Baseline: $\text{AR}(4)$
Models glucose as a linear combination of its four preceding 15-minute observations:

$$\hat{y}_{t+60} = \sum_{k=1}^4 \alpha_k y_{t - 15(k-1)} + \epsilon_t$$

- *Performance:* $\text{RMSE} = 19.84\text{ mg/dL}$, Clarke Zone A = $84.6\%$, Zone A+B = $98.8\%$. Serves as the primary statistical baseline that all advanced models must beat.

---

## 3. Boosted Decision Trees Architecture (Primary Production)

Gradient Boosted Decision Trees (GBDTs) were selected as the primary clinical production engine due to their superior probabilistic calibration, deterministic behavior, and native missingness handling:

```mermaid
flowchart LR
    A["Raw Clinical Input\n(CGM Lags, Labs, Meds)"] --> B["Native NaN Routing\n(No Mean Fill)"]
    B --> C["Weighted Loss\n(scale_pos_weight = 8.0)"]
    C --> D["Tree Ensemble\n(XGBoost / CatBoost)"]
    D --> E["Platt / Isotonic Scaling"]
    E --> F["Calibrated Risk Output\n(Brier <= 0.089)"]
```

### 3.1 Mathematical Formulation of Native Missingness Routing
Rather than imputing missing features with artificial averages, XGBoost and CatBoost assign missing values to the child branch that maximizes split gain:

$$\tilde{I}_L = I_L \cup \{i \in I_{\text{missing}} : \text{routed Left}\}, \quad \tilde{I}_R = I_R \cup \{i \in I_{\text{missing}} : \text{routed Right}\}$$

$$\mathcal{G}_{\text{split}} = \max\left( \mathcal{G}_{\text{default=Left}}, \mathcal{G}_{\text{default=Right}} \right)$$

This empirical routing preserves the predictive signal of missing diagnostic orders.

### 3.2 Handling Clinical Class Imbalance
Positive adverse outcomes are sparse (Hypoglycemia $\sim 10.60\%$, 30-day Readmission $\sim 11.28\%$). Base unweighted training results in conservative models that predict probabilities clustered near zero. MIND-DM applies loss upweighting:

$$w_{\text{pos}} = \frac{N_{\text{negative}}}{N_{\text{positive}}} \approx 7.86 \text{ to } 8.43$$

$$\mathcal{L}_{\text{weighted}}(\theta) = - \sum_{i=1}^N \left[ w_{\text{pos}} y_i \log \hat{p}_i + (1 - y_i) \log(1 - \hat{p}_i) \right]$$

---

## 4. Deep Recurrent Networks & Multimodal Temporal Fusion

To investigate high-density continuous telemetry, MIND-DM implemented and evaluated three recurrent architectures:

### 4.1 Continuous Time-Decay GRU (GRU-D)
GRU-D incorporates explicit observation masks $m_t$ and elapsed time deltas $\Delta t$:

$$\Gamma_t = \exp\left( - \max(0, W_\gamma \Delta t + b_\gamma) \right)$$

$$h_t = (1 - z_t) \odot (\Gamma_t \odot h_{t-1}) + z_t \odot \tilde{h}_t$$

### 4.2 Multimodal Temporal Cross-Attention
Fuses 15-minute continuous CGM time series with sparse tabular EHR laboratory panels:

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}}\right) V$$

Where Query $Q$ is derived from recent CGM trajectory embeddings, and Keys $K$ and Values $V$ are projected from the patient's longitudinal medication and comorbidity records.

---

## 5. Architectural Promotion Gate Verdict (ADR-001 & ADR-011)

In strict adherence to the project's **Epistemic Honesty Charter**, all models were subjected to an independent Promotion Gate:

| Dimension | Boosted Trees (CatBoost / XGBoost) | Deep Recurrent (LSTM / GRU / GRU-D) | Production Promotion Verdict |
|:---|:---:|:---:|:---:|
| **60m Glucose RMSE** | **16.92 mg/dL** [16.65, 17.18] | 17.84 mg/dL [17.48, 18.20] | **XGBoost Superior** (-5.1% lower error) |
| **Hypoglycemia AUROC** | **0.798** [0.785, 0.811] | 0.776 [0.761, 0.791] | **CatBoost Superior** (+0.022 AUROC) |
| **Calibration (Brier Score)** | **0.078** (Passes $\le 0.12$) | 0.098 (Passes $\le 0.12$) | **Boosted Trees Superior** |
| **Inference Latency ($p95$)** | **4.2 ms** (Real-time clinical) | 128.5 ms (30x slower) | **Boosted Trees Superior** |
| **Memory Footprint** | **2.8 MB** | 48.2 MB | **Boosted Trees Superior** |
| **Final Clinical Status** | **PRIMARY PRODUCTION CDS** | **RESEARCH REFERENCE ASSET** | **ADR-001 / ADR-011 RATIFIED** |

**Conclusion:** Deep recurrent models failed to demonstrate statistically significant incremental accuracy over gradient boosted trees to justify their 30x compute overhead and higher calibration error. Consequently, Boosted Trees are frozen as the primary clinical deployment engine.
