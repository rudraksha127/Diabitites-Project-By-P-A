# MIND-DM: Scientific Reproducibility & Determinism Protocol
## Document ID: `P03_REPRODUCIBILITY_PROTOCOL.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md)  
**Companion Documents:** [P03_EXPERIMENT_CONFIGURATION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_CONFIGURATION.md) | [P03_DATASET_PROVENANCE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATASET_PROVENANCE.md) | [P03_EXPERIMENT_TRACKING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_TRACKING.md) | [P03_MODEL_VERSIONING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_MODEL_VERSIONING.md) | [P03_DATA_SPLITTING_POLICY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATA_SPLITTING_POLICY.md)

---

## 1. Reproducibility Mandate & Scientific Truth

In medical AI research, claiming reproducibility without empirical rigor is scientific misconduct. MIND-DM adopts a rigorous, grounded protocol:
1. **Centralized Seeding Utility:** Pseudo-randomness across all libraries (Python `random`, `PYTHONHASHSEED`, NumPy, PyTorch, CUDA, Scikit-learn, LightGBM, CatBoost) is coordinated through a single centralized utility: [`src/mind_dm/utils/reproducibility.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/utils/reproducibility.py).
2. **Multi-Seed Validation Protocol:** No model performance is ever reported based on a single "lucky" random seed. Official benchmarks must report the mean and $95\%$ bootstrap confidence interval computed across five independent random seeds:
   $$\text{Seeds} \in \{42, 123, 456, 789, 101112\}$$
3. **Truth over Intent on GPU Determinism:** We explicitly reject false claims of 100% bitwise determinism on modern GPU accelerators. All known non-deterministic sources are formally cataloged, tracked, and reported in experiment metadata.

---

## 2. Seed Coordination Across Stacks

When `set_seed(seed, deterministic=True)` is invoked, the following operations are executed in lockstep:

```python
# 1. Standard Python Random
import random, os
random.seed(seed)
os.environ["PYTHONHASHSEED"] = str(seed)

# 2. NumPy Vectorized RNG
import numpy as np
np.random.seed(seed)

# 3. PyTorch CPU & GPU Tensors (if available)
import torch
torch.manual_seed(seed)
if torch.cuda.is_available():
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    if deterministic:
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        torch.use_deterministic_algorithms(True, warn_only=True)
```

For tree-based ensembles (LightGBM, CatBoost, XGBoost), the master seed is explicitly injected into their respective parameter dictionaries:
- LightGBM: `params["random_state"] = seed`, `params["feature_fraction_seed"] = seed`
- CatBoost: `params["random_seed"] = seed`
- Scikit-learn: `estimator(random_state=seed)`

---

## 3. Explicit Disclosure of Non-Deterministic Operations

The following hardware and algorithmic operations are fundamentally non-deterministic or exhibit run-to-run floating point variance under CUDA acceleration:

| Operation / Routine | Library & Subsystem | Mechanism of Non-Determinism | Mitigation / Audit Protocol |
| :--- | :--- | :--- | :--- |
| **Atomic Floating-Point Reductions (`atomicAdd`)** | CUDA Runtime | Thread warp execution order is non-deterministic; floating-point addition is non-associative: $(a+b)+c \neq a+(b+c)$. | Set `torch.use_deterministic_algorithms(True, warn_only=True)`. Report run variance. |
| **Scatter & Gather Backpropagation** | PyTorch / CUDA | Simultaneous gradient accumulation into duplicate indices. | Force CPU execution if strict bitwise repeatability is mandated for regulatory submission. |
| **Multi-Worker DataLoader Scheduling** | PyTorch Multiprocessing | Operating system thread and IPC scheduling jitter alters the delivery order of batches. | Pass deterministic `worker_init_fn` with seeded offsets: `base_seed + worker_id`. Single worker for audits. |
| **cuDNN Convolution Auto-Tuning** | NVIDIA cuDNN | `cudnn.benchmark = True` benchmarks several algorithms and non-deterministically selects the fastest kernel. | Enforce `torch.backends.cudnn.benchmark = False` and `cudnn.deterministic = True`. |
| **Cross-Platform FMA Instructions** | Host CPU / Hardware | Differences in Fused Multiply-Add (FMA) across Intel AVX-512 vs. AMD Zen vs. ARM NEON. | Record `platform.processor()` in experiment metadata. Prohibit cross-architecture bitwise diffs. |

---

## 4. Run Metadata Capture & Traceability

Every experiment execution captures an immutable environment snapshot logged directly to the experiment tracker:
- Universal random seed.
- Exact Python version and compiler (`sys.version`).
- Operating system, architecture, and platform string (`platform.platform()`).
- Git commit hash (`git rev-parse HEAD`) and dirty status (`git status --porcelain`).
- PyTorch version, CUDA version, cuDNN version, and GPU device names (if available).
- Complete dependency lock list.
