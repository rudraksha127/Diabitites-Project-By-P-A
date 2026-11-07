"""MIND-DM: Standard Medical Terminology Mapping Engine.

Translates heterogeneous clinic laboratory codes, drug strings, and diagnoses into
standard international vocabularies: LOINC, RxNorm, and ICD-10-CM.
"""

from typing import Any, Dict, Optional


class TerminologyMapper:
    """Enterprise terminology mapper for diabetes outpatient care."""

    # LOINC Analyte Crosswalk
    ANALYTE_MAP = {
        "glucose": {"loinc": "2339-0", "name": "Glucose [Mass/volume] in Blood", "unit": "mg/dL", "type": "CGM_GLUCOSE"},
        "cgm": {"loinc": "2339-0", "name": "Glucose [Mass/volume] in Interstitial fluid", "unit": "mg/dL", "type": "CGM_GLUCOSE"},
        "cgm_glucose": {"loinc": "2339-0", "name": "Glucose in Interstitial fluid", "unit": "mg/dL", "type": "CGM_GLUCOSE"},
        "fpg": {"loinc": "1558-6", "name": "Fasting glucose [Mass/volume] in Serum or Plasma", "unit": "mg/dL", "type": "LAB_FPG"},
        "fasting_glucose": {"loinc": "1558-6", "name": "Fasting glucose in Serum", "unit": "mg/dL", "type": "LAB_FPG"},
        "ppg": {"loinc": "1557-8", "name": "Postprandial glucose [Mass/volume] in Serum or Plasma", "unit": "mg/dL", "type": "LAB_PPG"},
        "postprandial_glucose": {"loinc": "1557-8", "name": "Postprandial glucose in Serum", "unit": "mg/dL", "type": "LAB_PPG"},
        "hba1c": {"loinc": "4548-4", "name": "Hemoglobin A1c/Hemoglobin.total in Blood", "unit": "%", "type": "LAB_HBA1C"},
        "a1c": {"loinc": "4548-4", "name": "Hemoglobin A1c in Blood", "unit": "%", "type": "LAB_HBA1C"},
        "glycated_hemoglobin": {"loinc": "4548-4", "name": "Glycated hemoglobin", "unit": "%", "type": "LAB_HBA1C"},
        "creatinine": {"loinc": "2160-0", "name": "Creatinine [Mass/volume] in Serum or Plasma", "unit": "mg/dL", "type": "LAB_CREATININE"},
        "serum_creatinine": {"loinc": "2160-0", "name": "Creatinine in Serum", "unit": "mg/dL", "type": "LAB_CREATININE"},
        "cholesterol": {"loinc": "2093-3", "name": "Cholesterol [Mass/volume] in Serum or Plasma", "unit": "mg/dL", "type": "LAB_CHOLESTEROL"},
        "total_cholesterol": {"loinc": "2093-3", "name": "Total Cholesterol in Serum", "unit": "mg/dL", "type": "LAB_CHOLESTEROL"},
        "systolic_bp": {"loinc": "8480-6", "name": "Systolic blood pressure", "unit": "mmHg", "type": "BP_SYSTOLIC"},
        "diastolic_bp": {"loinc": "8462-4", "name": "Diastolic blood pressure", "unit": "mmHg", "type": "BP_DIASTOLIC"},
        "bmi": {"loinc": "39156-5", "name": "Body mass index (BMI)", "unit": "kg/m^2", "type": "BMI"},
    }

    # RxNorm Medication Vocabulary (Adult T2DM Pharmacotherapy)
    MEDICATION_MAP = {
        "metformin": {"cui": "6809", "class": "Biguanide", "atc": "A10BA02", "name": "Metformin"},
        "glimepiride": {"cui": "25789", "class": "Sulfonylurea", "atc": "A10BB12", "name": "Glimepiride"},
        "glipizide": {"cui": "4821", "class": "Sulfonylurea", "atc": "A10BB07", "name": "Glipizide"},
        "glyburide": {"cui": "4815", "class": "Sulfonylurea", "atc": "A10BB01", "name": "Glyburide"},
        "pioglitazone": {"cui": "33738", "class": "Thiazolidinedione", "atc": "A10BG03", "name": "Pioglitazone"},
        "rosiglitazone": {"cui": "84108", "class": "Thiazolidinedione", "atc": "A10BG02", "name": "Rosiglitazone"},
        "sitagliptin": {"cui": "593411", "class": "DPP-4 Inhibitor", "atc": "A10BH01", "name": "Sitagliptin"},
        "vildagliptin": {"cui": "407428", "class": "DPP-4 Inhibitor", "atc": "A10BH02", "name": "Vildagliptin"},
        "linagliptin": {"cui": "1114195", "class": "DPP-4 Inhibitor", "atc": "A10BH05", "name": "Linagliptin"},
        "teneligliptin": {"cui": "1363683", "class": "DPP-4 Inhibitor", "atc": "A10BH", "name": "Teneligliptin"},
        "dapagliflozin": {"cui": "1488564", "class": "SGLT2 Inhibitor", "atc": "A10BK01", "name": "Dapagliflozin"},
        "empagliflozin": {"cui": "1545653", "class": "SGLT2 Inhibitor", "atc": "A10BK03", "name": "Empagliflozin"},
        "canagliflozin": {"cui": "1373458", "class": "SGLT2 Inhibitor", "atc": "A10BK02", "name": "Canagliflozin"},
        "acarbose": {"cui": "161", "class": "Alpha-glucosidase Inhibitor", "atc": "A10BF01", "name": "Acarbose"},
        "repaglinide": {"cui": "73032", "class": "Meglitinide", "atc": "A10BX02", "name": "Repaglinide"},
        "insulin": {"cui": "274783", "class": "Insulin Analogue", "atc": "A10A", "name": "Insulin"},
        "insulin glargine": {"cui": "274783", "class": "Long-acting Insulin", "atc": "A10AE04", "name": "Insulin Glargine"},
        "insulin aspart": {"cui": "285018", "class": "Rapid-acting Insulin", "atc": "A10AB05", "name": "Insulin Aspart"},
    }

    # ICD-9 to ICD-10 Diagnostic Crosswalk
    DIAGNOSIS_MAP = {
        "250.00": {"icd10": "E11.9", "description": "Type 2 diabetes mellitus without complications"},
        "250.02": {"icd10": "E11.65", "description": "Type 2 diabetes mellitus with hyperglycemia, uncontrolled"},
        "250.10": {"icd10": "E11.10", "description": "Type 2 diabetes mellitus with ketoacidosis without coma"},
        "250.20": {"icd10": "E11.00", "description": "Type 2 diabetes mellitus with hyperosmolarity without nonketotic hyperglycemic-hyperosmolar coma"},
        "250.40": {"icd10": "E11.21", "description": "Type 2 diabetes mellitus with diabetic nephropathy"},
        "250.50": {"icd10": "E11.319", "description": "Type 2 diabetes mellitus with unspecified diabetic retinopathy"},
        "250.60": {"icd10": "E11.40", "description": "Type 2 diabetes mellitus with diabetic neuropathy, unspecified"},
        "401.9": {"icd10": "I10", "description": "Essential (primary) hypertension"},
        "272.0": {"icd10": "E78.0", "description": "Pure hypercholesterolemia"},
        "272.4": {"icd10": "E78.5", "description": "Hyperlipidemia, unspecified"},
    }

    @classmethod
    def map_analyte(cls, raw_name: str) -> Optional[Dict[str, Any]]:
        """Maps raw lab analyte name to LOINC code and metadata."""
        clean = str(raw_name).lower().strip().replace("-", "_").replace(" ", "_")
        return cls.ANALYTE_MAP.get(clean)

    @classmethod
    def map_medication(cls, raw_name: str) -> Optional[Dict[str, Any]]:
        """Maps raw medication name to standard RxNorm CUI and ATC code."""
        clean = str(raw_name).lower().strip()
        for k, v in cls.MEDICATION_MAP.items():
            if k in clean:
                return v
        return None

    @classmethod
    def map_diagnosis(cls, raw_code: str) -> Optional[Dict[str, Any]]:
        """Maps ICD-9 diagnostic code to ICD-10-CM code and description."""
        clean = str(raw_code).strip()
        return cls.DIAGNOSIS_MAP.get(clean)
