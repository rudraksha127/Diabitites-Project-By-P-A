"""MIND-DM: Read-Only Dataset Schema Inspection Utility.

Inspects tabular datasets (CSV, TSV, XLSX, XLS) without modifying source data,
extracts structural column metadata, infers data types, detects sensitive fields,
and classifies clinical variable domains without loading entire datasets into memory.
"""

import argparse
import csv
import json
import logging
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Ensure src is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s]: %(message)s")
logger = logging.getLogger("mind_dm.inspect_schema")

# Semantic Domain Classifications (Prompt 06 Section 3)
DOMAIN_PATIENT_ID = "PATIENT_IDENTIFIER"
DOMAIN_ENCOUNTER_ID = "ENCOUNTER_IDENTIFIER"
DOMAIN_TIMESTAMP = "TIMESTAMP_DATE"
DOMAIN_GLUCOSE = "GLUCOSE_MEASUREMENT"
DOMAIN_LABORATORY = "LABORATORY_MEASUREMENT"
DOMAIN_MEDICATION_EVENT = "MEDICATION_EVENT"
DOMAIN_MEDICATION_DOSAGE = "MEDICATION_DOSAGE"
DOMAIN_PRESCRIPTION = "PRESCRIPTION_RECORD"
DOMAIN_DISPENSING = "DISPENSING_RECORD"
DOMAIN_ADHERENCE = "ADHERENCE_EVIDENCE"
DOMAIN_DEMOGRAPHIC = "DEMOGRAPHIC_VARIABLE"
DOMAIN_DIAGNOSIS = "CLINICAL_DIAGNOSIS"
DOMAIN_OUTCOME = "CLINICAL_OUTCOME"
DOMAIN_ACTIVITY_MEAL = "ACTIVITY_MEAL_INFO"
DOMAIN_SENSOR_QUALITY = "SENSOR_QUALITY_INDICATOR"
DOMAIN_ADMINISTRATIVE = "ADMINISTRATIVE_VARIABLE"
DOMAIN_UNKNOWN = "UNKNOWN_UNCLASSIFIED"


def classify_column_domain(col_name: str) -> str:
    """Classify column name into standard MIND-DM semantic domains based on keywords."""
    c = col_name.lower().strip()

    # Administrative & Utilization (Check before patient to avoid matching inpatient/outpatient)
    if any(k in c for k in ["payer_code", "medical_specialty", "num_procedures", "number_inpatient", "number_outpatient", "number_emergency", "inpatient", "outpatient"]):
        return DOMAIN_ADMINISTRATIVE

    # Identifiers
    if any(k in c for k in ["patient_nbr", "patient number", "patient_id", "subject_id", "patientid"]) or (
        "patient" in c and "inpatient" not in c and "outpatient" not in c
    ):
        return DOMAIN_PATIENT_ID
    if any(k in c for k in ["encounter_id", "hadm_id", "visit_id", "admission_type", "discharge_disp", "admission_source"]):
        return DOMAIN_ENCOUNTER_ID

    # Timestamps & Dates
    if any(k in c for k in ["date", "timestamp", "time", "year", "month", "day", "dob", "admittime"]):
        return DOMAIN_TIMESTAMP

    # Glucose measurements
    if any(k in c for k in ["cgm", "cbg", "glucose", "glu_serum", "fingerstick", "blood glucose"]):
        return DOMAIN_GLUCOSE

    # Lab biomarkers
    if any(k in c for k in [
        "hba1c", "a1c", "c-peptide", "cholesterol", "triglyceride", "creatinine",
        "egfr", "uric acid", "bun", "albumin", "ketone", "num_lab"
    ]):
        return DOMAIN_LABORATORY

    # Medication & Dosages
    med_names = [
        "insulin", "metformin", "repaglinide", "nateglinide", "chlorpropamide",
        "glimepiride", "glipizide", "glyburide", "pioglitazone", "rosiglitazone",
        "acarbose", "miglitol", "tolazamide", "hypoglycemic", "agents", "csii",
        "acetohexamide", "tolbutamide", "troglitazone", "examide", "citoglipton"
    ]
    if any(k in c for k in ["dose", "bolus", "basal", "iu", "mg/dl"]):
        return DOMAIN_MEDICATION_DOSAGE
    if any(m in c for m in med_names) or "diabetesmed" in c or "change" in c or "num_medications" in c:
        return DOMAIN_MEDICATION_EVENT

    # Demographics
    if any(k in c for k in ["gender", "race", "age", "height", "weight", "bmi", "smoking", "alcohol"]):
        return DOMAIN_DEMOGRAPHIC

    # Diagnoses & Comorbidities
    if any(k in c for k in ["diag_", "diagnosis", "diagnoses", "complications", "comorbidities", "diabetes duration", "duration of diabetes"]):
        return DOMAIN_DIAGNOSIS

    # Clinical Outcomes
    if any(k in c for k in ["readmitted", "mortality", "hypoglycemia", "death", "cvd", "mace"]):
        return DOMAIN_OUTCOME

    # Activity & Meal Info
    if any(k in c for k in ["dietary", "intake", "meal", "food", "饮食", "steps", "calories", "sleep", "heart_rate"]):
        return DOMAIN_ACTIVITY_MEAL

    # Administrative & Utilization
    if any(k in c for k in ["payer_code", "medical_specialty", "num_procedures", "number_inpatient", "number_outpatient", "number_emergency"]):
        return DOMAIN_ADMINISTRATIVE


    return DOMAIN_UNKNOWN


def is_sensitive_field(col_name: str) -> bool:
    """Detect whether a column name represents a potential sensitive identifier (PHI)."""
    c = col_name.lower().strip()
    if "outpatient" in c or "inpatient" in c or "procedure" in c:
        return False
    sensitive_keywords = [
        "patient_nbr", "patient number", "patient_id", "subject_id", "mrn", "ssn",
        "social_security", "name", "dob", "birth", "address", "phone", "zip",
        "postal", "encounter_id"
    ]
    return any(k in c for k in sensitive_keywords)



def inspect_csv(file_path: Path, max_rows: int = 10) -> Dict[str, Any]:
    """Inspect CSV or TSV file without loading the full file."""
    delimiter = ","
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            first_line = f.readline()
            if "\t" in first_line and "," not in first_line:
                delimiter = "\t"
            elif ";" in first_line and "," not in first_line:
                delimiter = ";"

            f.seek(0)
            reader = csv.reader(f, delimiter=delimiter)
            headers = next(reader, [])
            sample_rows = []
            for _ in range(max_rows):
                try:
                    row = next(reader)
                    sample_rows.append(row)
                except StopIteration:
                    break

        columns_meta: List[Dict[str, Any]] = []
        for idx, col in enumerate(headers):
            # Inferred data types from sample rows
            types_seen = set()
            for r in sample_rows:
                if idx < len(r):
                    val = r[idx].strip()
                    if val in ["", "?", "NULL", "None", "NaN"]:
                        types_seen.add("null")
                    elif re.match(r"^-?\d+$", val):
                        types_seen.add("int")
                    elif re.match(r"^-?\d+\.\d+$", val):
                        types_seen.add("float")
                    else:
                        types_seen.add("str")

            col_type = "str"
            if types_seen == {"int"}:
                col_type = "int"
            elif types_seen.issubset({"int", "float"}):
                col_type = "float"

            columns_meta.append({
                "column_index": idx + 1,
                "column_name": col,
                "inferred_type": col_type,
                "semantic_domain": classify_column_domain(col),
                "is_sensitive": is_sensitive_field(col),
            })

        return {
            "file": str(file_path),
            "format": "csv" if delimiter == "," else ("tsv" if delimiter == "\t" else "delimited"),
            "delimiter": delimiter,
            "column_count": len(headers),
            "columns": columns_meta,
            "inspected_sample_rows": len(sample_rows),
        }
    except Exception as e:
        logger.error(f"Failed to inspect CSV {file_path}: {e}")
        return {"file": str(file_path), "error": str(e), "columns": []}


def inspect_xlsx(file_path: Path, max_rows: int = 10) -> Dict[str, Any]:
    """Inspect XLSX file using openpyxl in read-only mode."""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
        sheets_meta = {}

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows_iter = ws.iter_rows(values_only=True)
            try:
                header_row = next(rows_iter)
            except StopIteration:
                sheets_meta[sheet_name] = {"columns": [], "column_count": 0}
                continue

            sample_rows = []
            for _ in range(max_rows):
                try:
                    row = next(rows_iter)
                    sample_rows.append(row)
                except StopIteration:
                    break

            columns_meta = []
            for idx, col in enumerate(header_row):
                if col is None:
                    continue
                col_str = str(col).strip()
                types_seen = {type(r[idx]).__name__ for r in sample_rows if idx < len(r) and r[idx] is not None}
                primary_type = "str"
                if "datetime" in str(types_seen):
                    primary_type = "datetime"
                elif "float" in types_seen:
                    primary_type = "float"
                elif "int" in types_seen:
                    primary_type = "int"

                columns_meta.append({
                    "column_index": idx + 1,
                    "column_name": col_str,
                    "inferred_type": primary_type,
                    "semantic_domain": classify_column_domain(col_str),
                    "is_sensitive": is_sensitive_field(col_str),
                })

            sheets_meta[sheet_name] = {
                "column_count": len(columns_meta),
                "columns": columns_meta,
                "inspected_sample_rows": len(sample_rows),
            }

        wb.close()
        return {
            "file": str(file_path),
            "format": "xlsx",
            "sheets": sheets_meta,
        }
    except Exception as e:
        logger.error(f"Failed to inspect XLSX {file_path}: {e}")
        return {"file": str(file_path), "error": str(e), "sheets": {}}


def inspect_xls(file_path: Path, max_rows: int = 10) -> Dict[str, Any]:
    """Inspect legacy XLS file using xlrd."""
    try:
        import xlrd
        wb = xlrd.open_workbook(file_path)
        sheets_meta = {}

        for sheet_name in wb.sheet_names():
            sheet = wb.sheet_by_name(sheet_name)
            if sheet.nrows == 0:
                sheets_meta[sheet_name] = {"columns": [], "column_count": 0}
                continue

            header_row = [sheet.cell_value(0, c) for c in range(sheet.ncols)]
            columns_meta = []
            for idx, col in enumerate(header_row):
                col_str = str(col).strip()
                # Sample types
                types_seen = set()
                for r in range(1, min(sheet.nrows, max_rows + 1)):
                    cell_type = sheet.cell_type(r, idx)
                    if cell_type == xlrd.XL_CELL_NUMBER:
                        types_seen.add("float")
                    elif cell_type == xlrd.XL_CELL_DATE:
                        types_seen.add("datetime")
                    elif cell_type == xlrd.XL_CELL_TEXT:
                        types_seen.add("str")

                primary_type = "str"
                if "datetime" in types_seen or "date" in col_str.lower():
                    primary_type = "datetime"
                elif "float" in types_seen:
                    primary_type = "float"

                columns_meta.append({
                    "column_index": idx + 1,
                    "column_name": col_str,
                    "inferred_type": primary_type,
                    "semantic_domain": classify_column_domain(col_str),
                    "is_sensitive": is_sensitive_field(col_str),
                })

            sheets_meta[sheet_name] = {
                "column_count": len(columns_meta),
                "columns": columns_meta,
                "inspected_sample_rows": min(sheet.nrows - 1, max_rows),
            }

        return {
            "file": str(file_path),
            "format": "xls",
            "sheets": sheets_meta,
        }
    except Exception as e:
        logger.error(f"Failed to inspect XLS {file_path}: {e}")
        return {"file": str(file_path), "error": str(e), "sheets": {}}


def inspect_file_schema(file_path: Path) -> Dict[str, Any]:
    """Dispatch schema inspection based on file extension."""
    ext = file_path.suffix.lower()
    if ext in [".csv", ".tsv", ".txt"]:
        return inspect_csv(file_path)
    elif ext == ".xlsx":
        return inspect_xlsx(file_path)
    elif ext == ".xls":
        return inspect_xls(file_path)
    else:
        return {
            "file": str(file_path),
            "error": f"Unsupported format: {ext}",
            "columns": [],
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MIND-DM Dataset Schema Inspection Utility")
    parser.add_argument("--path", type=str, required=True, help="Path to data file")
    parser.add_argument("--json", action="store_true", help="Output JSON format")
    args = parser.parse_args()

    result = inspect_file_schema(Path(args.path))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"File: {result.get('file')}")
        print(f"Format: {result.get('format')}")
        if "columns" in result:
            print(f"Total Columns: {result.get('column_count')}")
            for c in result.get("columns", []):
                sens = " [PHI/SENSITIVE]" if c.get("is_sensitive") else ""
                print(f"  {c['column_index']}. {c['column_name']} ({c['inferred_type']}) -> {c['semantic_domain']}{sens}")
        elif "sheets" in result:
            for sname, smeta in result["sheets"].items():
                print(f"Sheet '{sname}': {smeta.get('column_count')} columns")
                for c in smeta.get("columns", []):
                    sens = " [PHI/SENSITIVE]" if c.get("is_sensitive") else ""
                    print(f"  {c['column_index']}. {c['column_name']} ({c['inferred_type']}) -> {c['semantic_domain']}{sens}")
