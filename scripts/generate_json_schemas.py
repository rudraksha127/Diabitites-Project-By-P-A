"""Generate canonical JSON schemas from MIND-DM Pydantic domain models."""

import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mind_dm.data_engineering.canonical_schemas import (
    CGMObservationRecord,
    ClinicalObservationRecord,
    DiagnosisRecord,
    EncounterRecord,
    MedicationAdministrationEvent,
    MedicationDispensingEvent,
    OutcomeRecord,
    PatientRecord,
    PrescriptionEvent,
    ProvenanceRecord,
    RegimenChangeEvent,
)

schemas_dir = Path("schemas")
schemas_dir.mkdir(parents=True, exist_ok=True)

schema_map = {
    "patient.schema.json": PatientRecord,
    "cgm_observation.schema.json": CGMObservationRecord,
    "clinical_observation.schema.json": ClinicalObservationRecord,
    "medication_event.schema.json": PrescriptionEvent, # representative medication contract
    "diagnosis.schema.json": DiagnosisRecord,
    "encounter.schema.json": EncounterRecord,
    "outcome.schema.json": OutcomeRecord,
    "provenance.schema.json": ProvenanceRecord,
}

for filename, model in schema_map.items():
    out_path = schemas_dir / filename
    schema_dict = model.model_json_schema()
    # Add title and description header
    schema_dict["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(schema_dict, f, indent=2)
    print(f"Generated {out_path} ({len(schema_dict.get('properties', {}))} properties)")

print("All 8 canonical JSON Schema files generated successfully.")
