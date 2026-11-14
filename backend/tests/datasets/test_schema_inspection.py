"""Unit tests for MIND-DM dataset schema inspection and dictionary tools."""

import csv
from pathlib import Path
import openpyxl
import pytest

from scripts.datasets.build_data_dictionary import build_full_data_dictionary
from scripts.datasets.inspect_dataset_schema import (
    classify_column_domain,
    inspect_csv,
    inspect_file_schema,
    inspect_xlsx,
    is_sensitive_field,
)
from scripts.datasets.inspect_relationships import inspect_dataset_relationships
from scripts.datasets.validate_schema_registry import validate_all_registries


@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    return tmp_path


def test_classify_column_domain():
    assert classify_column_domain("patient_nbr") == "PATIENT_IDENTIFIER"
    assert classify_column_domain("encounter_id") == "ENCOUNTER_IDENTIFIER"
    assert classify_column_domain("cgm (mg/dl)") == "GLUCOSE_MEASUREMENT"
    assert classify_column_domain("A1Cresult") == "LABORATORY_MEASUREMENT"
    assert classify_column_domain("metformin") == "MEDICATION_EVENT"
    assert classify_column_domain("insulin dose - s.c.") == "MEDICATION_DOSAGE"
    assert classify_column_domain("readmitted") == "CLINICAL_OUTCOME"
    assert classify_column_domain("dietary intake") == "ACTIVITY_MEAL_INFO"
    assert classify_column_domain("random_unknown_field_xyz") == "UNKNOWN_UNCLASSIFIED"


def test_is_sensitive_field():
    assert is_sensitive_field("patient_nbr") is True
    assert is_sensitive_field("Patient Number") is True
    assert is_sensitive_field("encounter_id") is True
    assert is_sensitive_field("glucose_reading") is False
    assert is_sensitive_field("number_inpatient") is False
    assert is_sensitive_field("number_outpatient") is False


def test_inspect_csv_synthetic(temp_dir: Path):
    csv_file = temp_dir / "synthetic_clinical.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["encounter_id", "patient_nbr", "age", "A1Cresult", "readmitted"])
        writer.writerow(["1001", "501", "[60-70)", ">8", "NO"])
        writer.writerow(["1002", "502", "[50-60)", "Norm", "<30"])

    res = inspect_csv(csv_file)
    assert res["format"] == "csv"
    assert res["column_count"] == 5
    assert len(res["columns"]) == 5
    assert res["columns"][0]["semantic_domain"] == "ENCOUNTER_IDENTIFIER"
    assert res["columns"][0]["is_sensitive"] is True
    assert res["columns"][1]["semantic_domain"] == "PATIENT_IDENTIFIER"
    assert res["columns"][3]["semantic_domain"] == "LABORATORY_MEASUREMENT"
    assert res["columns"][4]["semantic_domain"] == "CLINICAL_OUTCOME"


def test_inspect_xlsx_synthetic(temp_dir: Path):
    xlsx_file = temp_dir / "synthetic_cgm.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "CGM_Data"
    ws.append(["Date", "CGM (mg / dl)", "Insulin dose - s.c."])
    ws.append(["2026-01-01 12:00", 125.5, 4.0])
    wb.save(xlsx_file)
    wb.close()

    res = inspect_xlsx(xlsx_file)
    assert res["format"] == "xlsx"
    assert "CGM_Data" in res["sheets"]
    sheet = res["sheets"]["CGM_Data"]
    assert sheet["column_count"] == 3
    assert sheet["columns"][0]["semantic_domain"] == "TIMESTAMP_DATE"
    assert sheet["columns"][1]["semantic_domain"] == "GLUCOSE_MEASUREMENT"
    assert sheet["columns"][2]["semantic_domain"] == "MEDICATION_DOSAGE"


def test_build_full_data_dictionary():
    dict_res = build_full_data_dictionary()
    assert "datasets" in dict_res
    assert "SHANGHAI_CGM_TRAJECTORIES" in dict_res["datasets"]
    assert "SHANGHAI_CLINICAL_SUMMARY" in dict_res["datasets"]
    assert "UCI_130_US_HOSPITALS" in dict_res["datasets"]

    cgm_fields = dict_res["datasets"]["SHANGHAI_CGM_TRAJECTORIES"]["fields"]
    assert len(cgm_fields) == 11

    uci_fields = dict_res["datasets"]["UCI_130_US_HOSPITALS"]["fields"]
    assert len(uci_fields) == 50


def test_inspect_dataset_relationships():
    rels = inspect_dataset_relationships()
    assert "relationships" in rels
    assert len(rels["relationships"]) >= 6

    rel_ids = [r["relationship_id"] for r in rels["relationships"]]
    assert "REL_SHANGHAI_SUMMARY_TO_CGM_T1D" in rel_ids
    assert "REL_UCI_PATIENT_TO_ENCOUNTERS" in rel_ids


def test_validate_all_registries():
    report = validate_all_registries()
    assert report["all_valid"] is True
    assert report["file_inventory"]["valid"] is True
    assert report["schema_registry"]["valid"] is True
    assert report["canonical_mapping"]["valid"] is True
    assert report["relationship_registry"]["valid"] is True
