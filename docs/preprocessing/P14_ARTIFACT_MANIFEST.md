# MIND-DM — Prompt 14: Model-Ready Artifact Manifest & Cryptographic Ledger

## 1. Directory Structure

All model-ready artifacts are systematically organized under [`data/model_ready/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/):

```
data/model_ready/
├── preprocessing_manifest.json        # Master cryptographic ledger (SHA-256)
├── preprocessing_summary.json         # Executive pipeline run summary & lineage stats
├── track_a/                           # Ambulatory CGM cohorts
│   ├── shanghai_t1dm/
│   │   ├── train/
│   │   │   ├── tabular_features.parquet
│   │   │   └── sequence_tensors.npz
│   │   ├── validation/
│   │   │   ├── tabular_features.parquet
│   │   │   └── sequence_tensors.npz
│   │   └── test/
│   │       ├── tabular_features.parquet
│   │       └── sequence_tensors.npz
│   └── shanghai_t2dm/
│       ├── train/
│       │   ├── tabular_features.parquet
│       │   └── sequence_tensors.npz
│       ├── validation/
│       │   ├── tabular_features.parquet
│       │   └── sequence_tensors.npz
│       └── test/
│           ├── tabular_features.parquet
│           └── sequence_tensors.npz
└── track_b/                           # Inpatient EHR cohort
    └── uci_130/
        ├── train/
        │   └── tabular_encounters.parquet
        ├── validation/
        │   └── tabular_encounters.parquet
        └── test/
            └── tabular_encounters.parquet
```

---

## 2. Master Cryptographic Manifest (SHA-256 Ledger)

Recorded from [`data/model_ready/preprocessing_manifest.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/model_ready/preprocessing_manifest.json):

### Track A: Shanghai T1DM ($N = 12$ Patients)
| Split | File Type | Relative Path | SHA-256 Hash | Windows / Rows |
| :--- | :--- | :--- | :--- | :--- |
| **Train** | Parquet | `track_a/shanghai_t1dm/train/tabular_features.parquet` | `0173fe19209400a7d0b78dc2471b0d3fad118f4a71f863d7d3880cf6fe534dfc` | 200 rows |
| **Train** | NPZ | `track_a/shanghai_t1dm/train/sequence_tensors.npz` | `631b3540be6fd29fb64450d53c84bfbeabd81b43bd7b031c9ab795ad7552d87d` | 200 seqs |
| **Validation** | Parquet | `track_a/shanghai_t1dm/validation/tabular_features.parquet` | `e3d7b787bb163708fa77ffd201855dbde9df008780766490e7900d0848df562e` | 50 rows |
| **Validation** | NPZ | `track_a/shanghai_t1dm/validation/sequence_tensors.npz` | `0fa700a441e730a48b62f7db505299921137e436bfd3b91321f9053a6e0ca891` | 50 seqs |
| **Test** | Parquet | `track_a/shanghai_t1dm/test/tabular_features.parquet` | `7f27e9d4ab05fd2c426f4aa698cb8cdaff9b9583adc008f852b1f902a8e93973` | 50 rows |
| **Test** | NPZ | `track_a/shanghai_t1dm/test/sequence_tensors.npz` | `763a25eff22644b7dc8a389929367b685e12d5004f2f4a1f2470a73e6e3c6656` | 50 seqs |

### Track A: Shanghai T2DM ($N = 105$ Patients)
| Split | File Type | Relative Path | SHA-256 Hash | Windows / Rows |
| :--- | :--- | :--- | :--- | :--- |
| **Train** | Parquet | `track_a/shanghai_t2dm/train/tabular_features.parquet` | `756d8786e76a3d76c92e8bb16c6481df82db426f4def285b6334517779a8ebd9` | 700 rows |
| **Train** | NPZ | `track_a/shanghai_t2dm/train/sequence_tensors.npz` | `7316cd615a7c89bfd3d941e45294927a4e4d1151fd700644724e50101d94fa56` | 700 seqs |
| **Validation** | Parquet | `track_a/shanghai_t2dm/validation/tabular_features.parquet` | `e6f7df22dd9a858a091072ff0a39712336428b4050ae607cd31aecdf1ce7fb42` | 150 rows |
| **Validation** | NPZ | `track_a/shanghai_t2dm/validation/sequence_tensors.npz` | `218cd3d18ee72bd5ede1a8f1db0bdf0f56268e327ce2efe6e12939ba6107db7f` | 150 seqs |
| **Test** | Parquet | `track_a/shanghai_t2dm/test/tabular_features.parquet` | `9cbe1932960eecf0437c718c72a54fdfd040aa51e5284e1a0dd9d28053de4800` | 150 rows |
| **Test** | NPZ | `track_a/shanghai_t2dm/test/sequence_tensors.npz` | `02a977f5d2375aeb0b78138a7d9df15ed7e1d36ac9fcc28f91074220d736abdc` | 150 seqs |

### Track B: UCI 130 Inpatient Hospitalizations
| Split | File Type | Relative Path | SHA-256 Hash | Encounters | Features |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | Parquet | `track_b/uci_130/train/tabular_encounters.parquet` | `4b206ac5ce328818161db741519bf73afb79df0d021321d7788f84985797f844` | 1,402 | 70 |
| **Validation** | Parquet | `track_b/uci_130/validation/tabular_encounters.parquet` | `261686fe61bbc4b7a1476e966c1f566c656437362d76d50ecb03e1d43721b1c5` | 304 | 70 |
| **Test** | Parquet | `track_b/uci_130/test/tabular_encounters.parquet` | `4f052e177935881a7e2e8caeeb1d3ec8741da5c01af403863ef65d45c729abd6` | 294 | 70 |
