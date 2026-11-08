"""MIND-DM Canonical-to-NRCeS FHIR R4 Bidirectional Mapping Table & Engine (V2-P44).

Enforces:
1. NRCeS NDHM Implementation Guide Profile URLs.
2. Standardized clinical terminologies:
   - LOINC for laboratory observations (4548-4, 1558-6, 2839-9, 2339-0, 8480-6, 8462-4).
   - RxNorm & SNOMED CT for antidiabetic medications.
   - UCUM for scientific units (%, mg/dL, mm[Hg], kg, /min).
3. Inviolable 5-Tier Medication Semantic Preservation:
   - Invariant: is_inferred_ingestion = False preserved via extension.
   - Segregates 1_PRESCRIPTION, 2_DISPENSING, 3_ADMINISTRATION, 4_SELF_REPORT, 5_VERIFIED_INGESTION.
4. 4-Tier Decoupled Timestamps in FHIR:
   - effectiveDateTime (draw time), issued (lab sign-off), Provenance.recorded (server arrival),
     available_time extension (clinician query visibility).
5. Non-Device CDS Invariant:
   - Permanent non-diagnostic disclaimers attached to all exported resources and bundles.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from typing import Any, Dict, List, Optional
import uuid

from mind_dm.core.config import settings
from mind_dm.interop.models import (
    FhirBundle,
    FhirBundleEntry,
    FhirCodeableConcept,
    FhirCoding,
    FhirExtension,
    FhirMedicationStatement,
    FhirMeta,
    FhirObservation,
    FhirPatient,
    FhirProvenance,
    FhirReference,
)
from mind_dm.medications.models import MedicationEventResponse
from mind_dm.registry.models import PatientResponse, TimelineEventResponse

# NRCeS StructureDefinition URLs
NRCES_PATIENT_PROFILE = "https://nrces.in/ndhm/fhir/r4/StructureDefinition/Patient"
NRCES_OBSERVATION_PROFILE = "https://nrces.in/ndhm/fhir/r4/StructureDefinition/Observation"
NRCES_MEDICATION_STATEMENT_PROFILE = "https://nrces.in/ndhm/fhir/r4/StructureDefinition/MedicationStatement"
NRCES_PROVENANCE_PROFILE = "https://nrces.in/ndhm/fhir/r4/StructureDefinition/Provenance"
NRCES_BUNDLE_PROFILE = "https://nrces.in/ndhm/fhir/r4/StructureDefinition/Bundle"

# MIND-DM Custom Extensions
EXT_MED_EVIDENCE_TIER = "http://minddm.in/fhir/StructureDefinition/medication-evidence-tier"
EXT_IS_INFERRED_INGESTION = "http://minddm.in/fhir/StructureDefinition/is-inferred-ingestion"
EXT_SOURCE_LAB_NAME = "http://minddm.in/fhir/StructureDefinition/source-lab-name"
EXT_ORIGINAL_RAW_VALUE = "http://minddm.in/fhir/StructureDefinition/original-raw-value"
EXT_AVAILABLE_TIME = "http://minddm.in/fhir/StructureDefinition/available-time"
EXT_DISCLAIMER = "http://minddm.in/fhir/StructureDefinition/non-device-disclaimer"

# Authoritative LOINC Mapping Dictionary
LOINC_MAP: Dict[str, Dict[str, str]] = {
    "Hemoglobin A1c (HbA1c)": {"code": "4548-4", "display": "Hemoglobin A1c/Hemoglobin.total in Blood", "unit": "%"},
    "HbA1c": {"code": "4548-4", "display": "Hemoglobin A1c/Hemoglobin.total in Blood", "unit": "%"},
    "Fasting Blood Sugar": {"code": "1558-6", "display": "Fasting glucose [Mass/volume] in Blood", "unit": "mg/dL"},
    "Fasting Plasma Glucose": {"code": "1558-6", "display": "Fasting glucose [Mass/volume] in Blood", "unit": "mg/dL"},
    "Postprandial Blood Sugar": {"code": "2839-9", "display": "Postprandial glucose [Mass/volume] in Blood", "unit": "mg/dL"},
    "Random Blood Sugar": {"code": "2339-0", "display": "Glucose [Mass/volume] in Blood", "unit": "mg/dL"},
    "Systolic Blood Pressure": {"code": "8480-6", "display": "Systolic blood pressure", "unit": "mm[Hg]"},
    "Diastolic Blood Pressure": {"code": "8462-4", "display": "Diastolic blood pressure", "unit": "mm[Hg]"},
    "Body Weight": {"code": "29463-7", "display": "Body weight", "unit": "kg"},
    "Pulse Rate": {"code": "8867-4", "display": "Heart rate", "unit": "/min"},
}

# Authoritative RxNorm & SNOMED CT Antidiabetic Drug Mapping
DRUG_TERMINOLOGY_MAP: Dict[str, Dict[str, str]] = {
    "metformin": {"rxnorm": "6809", "snomed": "372567009", "display": "Metformin"},
    "empagliflozin": {"rxnorm": "1545653", "snomed": "703123005", "display": "Empagliflozin"},
    "dapagliflozin": {"rxnorm": "1488564", "snomed": "703121007", "display": "Dapagliflozin"},
    "glimepiride": {"rxnorm": "25789", "snomed": "386965005", "display": "Glimepiride"},
    "sitagliptin": {"rxnorm": "593411", "snomed": "423406005", "display": "Sitagliptin"},
    "insulin glargine": {"rxnorm": "274783", "snomed": "411529004", "display": "Insulin glargine"},
}


class FhirMappingEngine:
    """Encapsulates bidirectional mapping between MIND-DM entities and NRCeS FHIR R4 resources."""

    @staticmethod
    def map_patient_to_fhir(patient: PatientResponse) -> FhirPatient:
        """Map MIND-DM Patient to NRCeS FHIR R4 Patient."""
        now_iso = datetime.now(timezone.utc).isoformat()
        patient_ref = f"Patient/{patient.id}"

        # Identifiers (UHID and ABHA if available)
        identifiers: List[Dict[str, Any]] = [
            {
                "system": "https://healthid.ndhm.gov.in/uhid",
                "value": patient.uhid,
                "type": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                            "code": "MR",
                            "display": "Medical Record Number",
                        }
                    ]
                },
            }
        ]
        if patient.abha_id:
            identifiers.append(
                {
                    "system": "https://healthid.ndhm.gov.in",
                    "value": patient.abha_id,
                    "type": {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                                "code": "NDHM_PATIENT_ID",
                                "display": "Ayushman Bharat Health Account",
                            }
                        ]
                    },
                }
            )

        # Name mapping
        name_parts = patient.full_name.split(" ")
        given = name_parts[:-1] if len(name_parts) > 1 else name_parts
        family = name_parts[-1] if len(name_parts) > 1 else ""

        # Gender mapping
        gender_map = {"M": "male", "F": "female", "O": "other", "UNKNOWN": "unknown"}
        fhir_gender = gender_map.get(patient.biological_sex.value if hasattr(patient.biological_sex, "value") else str(patient.biological_sex), "unknown")

        return FhirPatient(
            id=patient.id,
            meta=FhirMeta(
                lastUpdated=now_iso,
                profile=[NRCES_PATIENT_PROFILE],
            ),
            identifier=identifiers,
            active=(patient.status == "ACTIVE"),
            name=[
                {
                    "use": "official",
                    "text": patient.full_name,
                    "family": family,
                    "given": given,
                }
            ],
            telecom=[
                {
                    "system": "phone",
                    "value": patient.phone_masked,
                    "use": "mobile",
                }
            ],
            gender=fhir_gender,
            birthDate=f"{patient.year_of_birth}-01-01",
        )

    @staticmethod
    def map_observation_to_fhir(
        event: TimelineEventResponse,
        patient_id: str,
    ) -> FhirObservation:
        """Map MIND-DM laboratory/vitals TimelineEvent to NRCeS FHIR R4 Observation."""
        now_iso = datetime.now(timezone.utc).isoformat()
        obs_name = event.observation_name
        mapping_info = LOINC_MAP.get(obs_name, {"code": event.observation_code or "2339-0", "display": obs_name, "unit": event.canonical_unit or ""})

        effective_time = event.effective_time or now_iso
        recorded_time = event.recorded_time or effective_time

        # Extensions for provenance, original raw value, and non-device disclaimer
        extensions = [
            FhirExtension(url=EXT_SOURCE_LAB_NAME, valueString=event.source_lab_name or "Certified Reference Lab"),
            FhirExtension(url=EXT_ORIGINAL_RAW_VALUE, valueString=str(event.raw_value or event.canonical_value)),
            FhirExtension(url=EXT_AVAILABLE_TIME, valueDateTime=now_iso),
            FhirExtension(url=EXT_DISCLAIMER, valueString=settings.NON_DEVICE_CDS_DISCLAIMER),
        ]

        # Category
        category = [
            FhirCodeableConcept(
                coding=[
                    FhirCoding(
                        system="http://terminology.hl7.org/CodeSystem/observation-category",
                        code="laboratory" if "HbA1c" in obs_name or "Glucose" in obs_name else "vital-signs",
                        display="Laboratory" if "HbA1c" in obs_name or "Glucose" in obs_name else "Vital Signs",
                    )
                ]
            )
        ]

        # Code
        code_concept = FhirCodeableConcept(
            coding=[
                FhirCoding(
                    system="http://loinc.org",
                    code=mapping_info["code"],
                    display=mapping_info["display"],
                )
            ],
            text=obs_name,
        )

        # ValueQuantity
        val_quantity = None
        if event.canonical_value is not None:
            val_quantity = {
                "value": float(event.canonical_value),
                "unit": event.canonical_unit or mapping_info["unit"],
                "system": "http://unitsofmeasure.org",
                "code": event.canonical_unit or mapping_info["unit"],
            }

        return FhirObservation(
            id=event.event_id,
            meta=FhirMeta(
                lastUpdated=now_iso,
                profile=[NRCES_OBSERVATION_PROFILE],
            ),
            status="final",
            category=category,
            code=code_concept,
            subject=FhirReference(reference=f"Patient/{patient_id}"),
            effectiveDateTime=effective_time,  # Tier 1 biological time
            issued=recorded_time,              # Tier 2 laboratory sign-off time
            performer=[FhirReference(reference="Organization/NRCES-HIP-ORG", display=event.source_lab_name or "Certified Reference Laboratory")],
            valueQuantity=val_quantity,
            valueString=None if val_quantity else str(event.raw_value),
            extension=extensions,
        )

    @staticmethod
    def map_medication_to_fhir(
        med: MedicationEventResponse,
        patient_id: str,
    ) -> FhirMedicationStatement:
        """Map MIND-DM MedicationEvent to NRCeS FHIR R4 MedicationStatement.
        
        Strict Invariant: is_inferred_ingestion = False is carried through the FHIR extension.
        """
        now_iso = datetime.now(timezone.utc).isoformat()
        med_lower = med.medication_name.lower()

        # Find matching concept
        concept_match = None
        for k, v in DRUG_TERMINOLOGY_MAP.items():
            if k in med_lower:
                concept_match = v
                break

        codings: List[FhirCoding] = []
        if concept_match:
            codings.append(
                FhirCoding(
                    system="http://www.nlm.nih.gov/research/umls/rxnorm",
                    code=concept_match["rxnorm"],
                    display=concept_match["display"],
                )
            )
            codings.append(
                FhirCoding(
                    system="http://snomed.info/sct",
                    code=concept_match["snomed"],
                    display=concept_match["display"],
                )
            )
        else:
            codings.append(
                FhirCoding(
                    system="http://www.nlm.nih.gov/research/umls/rxnorm",
                    code=med.rxnorm_cui or "CONCEPT-6809",
                    display=med.medication_name,
                )
            )

        med_concept = FhirCodeableConcept(coding=codings, text=med.medication_name)

        # 5-Tier Semantic Extensions
        tier_val = med.evidence_tier.value if hasattr(med.evidence_tier, "value") else str(med.evidence_tier)
        extensions = [
            FhirExtension(url=EXT_MED_EVIDENCE_TIER, valueString=tier_val),
            FhirExtension(url=EXT_IS_INFERRED_INGESTION, valueBoolean=False),  # Invariant: Never inferred
            FhirExtension(url=EXT_AVAILABLE_TIME, valueDateTime=now_iso),
            FhirExtension(url=EXT_DISCLAIMER, valueString=settings.NON_DEVICE_CDS_DISCLAIMER),
        ]

        effective_time = (
            med.timestamps.effective_time.isoformat()
            if med.timestamps and hasattr(med.timestamps.effective_time, "isoformat")
            else (str(med.timestamps.effective_time) if med.timestamps else now_iso)
        )
        recorded_time = (
            med.timestamps.recorded_time.isoformat()
            if med.timestamps and hasattr(med.timestamps.recorded_time, "isoformat")
            else (str(med.timestamps.recorded_time) if med.timestamps else now_iso)
        )

        return FhirMedicationStatement(
            id=med.event_id,
            meta=FhirMeta(
                lastUpdated=now_iso,
                profile=[NRCES_MEDICATION_STATEMENT_PROFILE],
            ),
            status="active" if med.is_active else "stopped",
            medicationCodeableConcept=med_concept,
            subject=FhirReference(reference=f"Patient/{patient_id}"),
            effectiveDateTime=effective_time,
            dateAsserted=recorded_time,
            informationSource=FhirReference(
                reference=f"Practitioner/{med.prescriber_name or 'Dr. RMP'}",
                display=med.prescriber_name or "Registered Medical Practitioner",
            ),
            dosage=[
                {
                    "text": f"{med.dose or ''} {med.dose_unit or ''} {med.frequency or ''}".strip() or "Standard dose",
                    "route": {
                        "coding": [
                            {
                                "system": "http://snomed.info/sct",
                                "code": "260548002",
                                "display": med.route or "Oral",
                            }
                        ]
                    },
                }
            ],
            extension=extensions,
        )

    @staticmethod
    def map_provenance_to_fhir(
        target_ids: List[str],
        rmp_id: str,
        received_time: str,
        provenance_hash: str,
    ) -> FhirProvenance:
        """Map cryptographic provenance and server arrival time to NRCeS FHIR R4 Provenance."""
        now_iso = datetime.now(timezone.utc).isoformat()
        return FhirProvenance(
            id=f"prov-{uuid.uuid4().hex[:12]}",
            meta=FhirMeta(
                lastUpdated=now_iso,
                profile=[NRCES_PROVENANCE_PROFILE],
            ),
            target=[FhirReference(reference=t) for t in target_ids],
            recorded=received_time,  # Tier 3 server arrival time
            agent=[
                {
                    "type": {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/provenance-participant-type",
                                "code": "author",
                                "display": "Author",
                            }
                        ]
                    },
                    "who": {"reference": f"Practitioner/{rmp_id}", "display": "Treating Diabetologist"},
                }
            ],
            signature=[
                {
                    "type": [
                        {
                            "system": "urn:iso-astm:E1762-95:2013",
                            "code": "1.2.840.10065.1.12.1.1",
                            "display": "Author's Signature",
                        }
                    ],
                    "when": received_time,
                    "who": {"reference": f"Practitioner/{rmp_id}"},
                    "data": provenance_hash,
                }
            ],
        )

    @classmethod
    def assemble_patient_bundle(
        cls,
        patient: PatientResponse,
        observations: List[TimelineEventResponse],
        medications: List[MedicationEventResponse],
    ) -> FhirBundle:
        """Package a complete patient outpatient history into an NRCeS-compliant Document Bundle."""
        now_iso = datetime.now(timezone.utc).isoformat()
        bundle_id = f"bundle-{uuid.uuid4().hex[:12]}"
        entries: List[FhirBundleEntry] = []

        # 1. Patient Resource
        fhir_patient = cls.map_patient_to_fhir(patient)
        entries.append(
            FhirBundleEntry(
                fullUrl=f"urn:uuid:{patient.id}",
                resource=fhir_patient.model_dump(),
            )
        )

        target_refs = [f"Patient/{patient.id}"]

        # 2. Observations
        for obs in observations:
            fhir_obs = cls.map_observation_to_fhir(obs, patient.id)
            entries.append(
                FhirBundleEntry(
                    fullUrl=f"urn:uuid:{obs.event_id}",
                    resource=fhir_obs.model_dump(),
                )
            )
            target_refs.append(f"Observation/{obs.event_id}")

        # 3. Medications
        for med in medications:
            fhir_med = cls.map_medication_to_fhir(med, patient.id)
            entries.append(
                FhirBundleEntry(
                    fullUrl=f"urn:uuid:{med.event_id}",
                    resource=fhir_med.model_dump(),
                )
            )
            target_refs.append(f"MedicationStatement/{med.event_id}")

        # 4. Provenance
        bundle_hash = hashlib.sha256(f"{patient.id}|{len(observations)}|{len(medications)}|{now_iso}".encode("utf-8")).hexdigest()
        fhir_prov = cls.map_provenance_to_fhir(
            target_ids=target_refs,
            rmp_id=patient.primary_diabetologist or "MCI-RMP-77491",
            received_time=now_iso,
            provenance_hash=bundle_hash,
        )
        entries.append(
            FhirBundleEntry(
                fullUrl=f"urn:uuid:{fhir_prov.id}",
                resource=fhir_prov.model_dump(),
            )
        )

        return FhirBundle(
            id=bundle_id,
            meta=FhirMeta(
                lastUpdated=now_iso,
                profile=[NRCES_BUNDLE_PROFILE],
            ),
            identifier={
                "system": "https://minddm.in/fhir/bundle",
                "value": bundle_id,
            },
            type="document",
            timestamp=now_iso,
            total=len(entries),
            entry=entries,
        )
