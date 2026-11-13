"""MIND-DM: Centralized Reproducibility and Determinism Utility.

Manages pseudo-random seeds across standard libraries (random, NumPy, PyTorch, CUDA),
introspects environment execution metadata, and documents known non-deterministic
hardware operations.
"""

import os
import platform
import random
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def get_git_commit_hash() -> Optional[str]:
    """Retrieve the current Git commit hash if in a Git repository."""
    try:
        commit_hash = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True
        ).strip()
        return commit_hash
    except Exception:
        return None


def get_git_dirty_status() -> Optional[bool]:
    """Check if the Git working directory has uncommitted changes."""
    try:
        status_output = subprocess.check_output(
            ["git", "status", "--porcelain"],
            stderr=subprocess.DEVNULL,
            text=True
        ).strip()
        return len(status_output) > 0
    except Exception:
        return None


def get_nondeterministic_operations_disclosure() -> List[Dict[str, str]]:
    """Return an explicit disclosure list of known non-deterministic hardware/library operations.

    Scientific Integrity Invariant: Never claim perfectly deterministic execution
    when hardware or framework operations cannot guarantee it.
    """
    return [
        {
            "operation": "CUDA atomicAdd Reduction",
            "library": "PyTorch / CUDA",
            "mechanism": "Floating-point addition order varies non-deterministically across thread warps.",
            "mitigation": "Use torch.use_deterministic_algorithms(True); expect performance degradation or exceptions."
        },
        {
            "operation": "PyTorch Scatter / Gather Gradients",
            "library": "PyTorch",
            "mechanism": "Parallel scatter accumulation on GPU is inherently non-deterministic.",
            "mitigation": "Evaluate operations on CPU or pin threads if exact bitwise repeatability is mandated."
        },
        {
            "operation": "DataLoader Worker Process Scheduling",
            "library": "PyTorch / Multiprocessing",
            "mechanism": "OS-level IPC and thread scheduling jitter alters worker batch delivery order.",
            "mitigation": "Set worker_init_fn with deterministic per-worker seed offsets; single-worker mode for audits."
        },
        {
            "operation": "cuDNN Convolution Auto-Tuning",
            "library": "NVIDIA cuDNN",
            "mechanism": "cuDNN benchmark mode evaluates multiple algorithms and selects fastest non-deterministically.",
            "mitigation": "Enforce torch.backends.cudnn.benchmark = False and cudnn.deterministic = True."
        },
        {
            "operation": "Cross-Architecture Floating Point Discrepancies",
            "library": "Hardware (x86 vs ARM / AVX vs FMA)",
            "mechanism": "Different fused multiply-add (FMA) instructions produce slight LSB floating-point deviations.",
            "mitigation": "Report platform architecture in all experiment metadata; do not compare bitwise across CPUs."
        }
    ]


def set_seed(seed: int = 42, deterministic: bool = True) -> Dict[str, Any]:
    """Initialize random seeds across all applicable libraries.

    Args:
        seed: The integer pseudo-random seed to set.
        deterministic: Whether to enforce deterministic algorithms where supported.

    Returns:
        A dictionary containing the reproducibility metadata and environment state.
    """
    metadata: Dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "seed": seed,
        "requested_deterministic": deterministic,
        "python_hash_seed_set": False,
        "numpy_seed_set": False,
        "torch_seed_set": False,
        "cuda_seed_set": False,
        "deterministic_algorithms_enforced": False,
    }

    # 1. Standard Python random
    random.seed(seed)

    # 2. Python internal hash seed
    os.environ["PYTHONHASHSEED"] = str(seed)
    metadata["python_hash_seed_set"] = True

    # 3. NumPy
    try:
        import numpy as np
        np.random.seed(seed)
        metadata["numpy_seed_set"] = True
        metadata["numpy_version"] = np.__version__
    except ImportError:
        metadata["numpy_version"] = None

    # 4. PyTorch & CUDA (if installed)
    try:
        import torch
        torch.manual_seed(seed)
        metadata["torch_seed_set"] = True
        metadata["torch_version"] = torch.__version__

        if torch.cuda.is_available():
            torch.cuda.manual_seed(seed)
            torch.cuda.manual_seed_all(seed)
            metadata["cuda_seed_set"] = True
            metadata["cuda_device_count"] = torch.cuda.device_count()
            metadata["cuda_device_name"] = torch.cuda.get_device_name(0) if torch.cuda.device_count() > 0 else None

            if deterministic:
                torch.backends.cudnn.deterministic = True
                torch.backends.cudnn.benchmark = False
                try:
                    torch.use_deterministic_algorithms(True, warn_only=True)
                    metadata["deterministic_algorithms_enforced"] = True
                except Exception as e:
                    metadata["deterministic_algorithms_warning"] = str(e)
        else:
            metadata["cuda_available"] = False
    except ImportError:
        metadata["torch_version"] = None
        metadata["cuda_available"] = False

    # 5. Environment & Git Lineage
    metadata["python_version"] = sys.version.split()[0]
    metadata["platform"] = platform.platform()
    metadata["git_commit_hash"] = get_git_commit_hash()
    metadata["git_dirty"] = get_git_dirty_status()

    return metadata


def get_environment_metadata() -> Dict[str, Any]:
    """Capture full environment provenance metadata for an experiment run."""
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "machine": platform.machine(),
        "git_commit": get_git_commit_hash(),
        "git_dirty": get_git_dirty_status(),
        "nondeterministic_operations": get_nondeterministic_operations_disclosure(),
    }
