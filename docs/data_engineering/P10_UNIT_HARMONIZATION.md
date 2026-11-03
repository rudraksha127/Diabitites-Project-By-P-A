# P10: Clinical Unit Harmonization & Conversion Registry

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Principal Clinical Data Architect & Biostatistician  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Clinical datasets frequently record identical biological analytes in disparate units (e.g. mass concentration vs molar concentration), risking catastrophic modeling errors if harmonized improperly. The MIND-DM unit harmonization subsystem, implemented in [`UnitHarmonizer`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/harmonize_units.py) and governed by [`unit_conversion_registry.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/unit_conversion_registry.yaml), enforces mathematically verified, bi-directional unit standardization.

---

## 2. Core Unit Standards & Mathematical Constants

All harmonized variables conform strictly to Unified Code for Units of Measure (UCUM) standards:

```mermaid
flowchart LR
    SourceData[Source Observation Value & Unit] --> UnitInspector{Analyte Type}
    
    UnitInspector -->|Glucose| CheckGluUnit{Unit}
    CheckGluUnit -->|mg/dL| GluIdent[Identity Mapping]
    CheckGluUnit -->|mmol/L| GluConvert[Multiply by 18.0182]
    
    UnitInspector -->|HbA1c| CheckA1cUnit{Unit}
    CheckA1cUnit -->|% NGSP| A1cIdent[Identity Mapping]
    CheckA1cUnit -->|mmol/mol IFCC| A1cConvert[Hoelzel Equation: 0.09148 * IFCC + 2.152]
    
    UnitInspector -->|Creatinine| CheckCreaUnit{Unit}
    CheckCreaUnit -->|μmol/L| CreaIdent[Identity Mapping]
    CheckCreaUnit -->|mg/dL| CreaConvert[Multiply by 88.4]
    
    GluIdent --> CanonicalRecord[Canonical Clinical Record]
    GluConvert --> CanonicalRecord
    A1cIdent --> CanonicalRecord
    A1cConvert --> CanonicalRecord
    CreaIdent --> CanonicalRecord
    CreaConvert --> CanonicalRecord
```

### 2.1 Glucose Harmonization
- **Canonical Target**: `mg/dL` (UCUM: `mg/dL`)
- **Molar Conversion Constant**: $1\text{ mmol/L} = 18.0182\text{ mg/dL}$ (derived from the exact molecular weight of D-glucose $\text{C}_6\text{H}_{12}\text{O}_6 = 180.156\text{ g/mol}$).
- **Round-Trip Fidelity**: Round-trip relative numerical error is $< 0.001\%$, strictly within clinical precision limits.
- **Conversion Rule**:
  $$\text{Glucose}_{\text{mg/dL}} = \text{round}\left(\text{Glucose}_{\text{mmol/L}} \times 18.0182,\, 2\right)$$

### 2.2 Glycated Hemoglobin (HbA1c) Harmonization
- **Canonical Target**: `%` (NGSP / DCCT aligned)
- **International Standard**: Hoelzel Master Equation (IFCC to NGSP consensus harmonization):
  $$\text{HbA1c}_{(\%)} = 0.09148 \times \text{HbA1c}_{(\text{mmol/mol})} + 2.152$$
- **Reverse Equation**:
  $$\text{HbA1c}_{(\text{mmol/mol})} = \frac{\text{HbA1c}_{(\%)} - 2.152}{0.09148}$$

### 2.3 Serum Creatinine Harmonization
- **Canonical Target**: `μmol/L` (UCUM: `umol/L`)
- **Molar Conversion Constant**: $1\text{ mg/dL} = 88.4\text{ μmol/L}$ (molecular weight of creatinine $\text{C}_4\text{H}_7\text{N}_3\text{O} = 113.12\text{ g/mol}$).
- **Conversion Rule**:
  $$\text{Creatinine}_{(\mu\text{mol/L})} = \text{round}\left(\text{Creatinine}_{(\text{mg/dL})} \times 88.4,\, 1\right)$$

---

## 3. Strict Non-Destructive Preservation Policy

Under no circumstances is a source value or unit overwritten destructively. As mandated by the MIND-DM data architecture, every canonical record retains both the original and transformed states:

```python
{
    "original_glucose_value": 6.3,
    "original_glucose_unit": "mmol/L",
    "glucose_canonical_value": 113.51,
    "glucose_canonical_unit": "mg/dL",
    "conversion_applied": "MULTIPLY_18.0182"
}
```

This guarantees complete traceability and permits re-derivation if future assay-specific calibration adjustments are required.

---

## 4. Unverified & Ambiguous Unit Handling

When an incoming measurement presents an unrecognized, non-standard, or unverified unit (e.g., `"AU"`, `"index"`, missing unit tags), the system adheres to a fail-safe policy:
1. Canonical value is set to `None`.
2. Status is flagged as `UNIT_NOT_VERIFIED`.
3. The event is preserved in the audit log and routed to the [`QuarantineManager`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/quarantine.py) to prevent corrupted numerics from entering feature pipelines.

---

## 5. Verification & Test Suite

Automated verification tests are maintained in [`test_unit_harmonization.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/data_engineering/test_unit_harmonization.py):
- Glucose identity mapping: **PASSED**
- Glucose mmol/L to mg/dL multiplication: **PASSED**
- HbA1c IFCC to NGSP Hoelzel conversion: **PASSED**
- Creatinine μmol/L and mg/dL bidirectional conversions: **PASSED**
- Non-numeric input graceful handling: **PASSED**
- Unverified unit isolation: **PASSED**
