# MIND-DM: Environment Setup & Dependency Guide
## Document ID: `P03_ENVIRONMENT_SETUP.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Engineering Specification  
**Foundation References:** [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md)  
**Companion Documents:** [P03_TESTING_STANDARDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/development/P03_TESTING_STANDARDS.md) | [P03_RESEARCH_CODING_STANDARDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/development/P03_RESEARCH_CODING_STANDARDS.md)

---

## 1. System Requirements & Runtimes

- **Operating System:** Windows 10/11, macOS (Apple Silicon / Intel), or Linux (Ubuntu 22.04 LTS+).
- **Python Runtime:** Python 3.11.x or 3.12.x (64-bit required; Python 3.11 recommended for maximum PyTorch and C-extension stability).
- **Version Control:** Git 2.40+ configured with LongPaths enabled on Windows.
- **Hardware Acceleration:** Optional NVIDIA GPU with CUDA 11.8 or 12.1+; full automatic fallback to CPU execution if no GPU is detected.

---

## 2. Step-by-Step Installation Protocol

### Step 1: Clone Repository & Enable Long Paths (Windows)
```powershell
# In PowerShell as Administrator (if required):
git config --global core.longpaths true

# Navigate to project directory:
cd "c:\Users\lucky\OneDrive\Desktop\Diabities by Ankita Ma'am"
```

### Step 2: Initialize Virtual Environment
```powershell
# Create dedicated virtual environment using Python 3.11
python -m venv .venv

# Activate environment on Windows PowerShell:
.venv\Scripts\Activate.ps1

# (On Linux/macOS: source .venv/bin/activate)

# Upgrade core packaging tools:
python -m pip install --upgrade pip setuptools wheel
```

### Step 3: Install Project Dependencies
Dependencies are managed through optional extra groups in [`pyproject.toml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/pyproject.toml):

```powershell
# For Core Development & Testing (CPU-only, lightweight):
pip install -e ".[dev]"

# For Full Machine Learning, Tracking, and Deep Learning:
pip install -e ".[ml,deep-learning,xai,tracking,api,viz]"

# Alternatively, install all extras simultaneously:
pip install -e ".[all]"
```

### Step 4: Configure Local Secrets & Environment
```powershell
# Copy environment configuration template:
Copy-Item .env.example .env

# Generate a cryptographically secure 256-bit hexadecimal salt for pseudonymization:
python -c "import secrets; print('PSEUDONYMIZATION_SALT=' + secrets.token_hex(32))"
```
Update `.env` with the generated salt. **Never commit `.env` to Git.**

---

## 3. GPU Acceleration & CUDA Compatibility

If training deep sequential models (GRU-D, PatchTST, Neural ODEs) with GPU acceleration:
- Verify CUDA availability:
  ```powershell
  python -c "import torch; print('CUDA Available:', torch.cuda.is_available(), 'Count:', torch.cuda.device_count())"
  ```
- If CUDA is not detected, install the official PyTorch CUDA index:
  ```powershell
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
  ```
- **Automatic Fallback:** All modules in `src/mind_dm/models` check `torch.cuda.is_available()` and automatically fall back to CPU execution if no accelerator is present, ensuring zero crashes on CPU workstations.

---

## 4. Verification Check

To verify that the installation is fully functional, run the automated test suite:
```powershell
python -m pytest tests -v
```
All contract and unit tests must report `PASSED`.
