"""MIND-DM FHIR R4 & ABDM Interoperability Domain Models (V2-P44).

Statutory Invariants & Governance Principles:
1. NRCeS & ABDM FHIR R4 Profile Alignment:
   - Patient Profile: https://nrces.in/ndhm/fhir/r4/StructureDefinition/Patient
   - Observation Profile: https://nrces.in/ndhm/fhir/r4/StructureDefinition/Observation
   - MedicationStatement Profile: https://nrces.in/ndhm/fhir/r4/StructureDefinition/MedicationStatement
   - DocumentReference Profile: https://nrces.in/ndhm/fhir/r4/StructureDefinition/DocumentReference
   - Provenance Profile: https://nrces.in/ndhm/fhir/r4/StructureDefinition/Provenance
   - Bundle Profile: https://nrces.in/ndhm/fhir/r4/StructureDefinition/Bundle
2. Acceptance Gate Invariant (INV-ABDM-CERT):
   - Never claim official ABDM / NHA certification from mapping-only tests.
   - Status explicitly asserted as MAPPING_AND_CONFORMANCE_READY (Pre-certification sandbox alignment).
3. 5-Tier Medication Semantic Preservation:
   - Carries `is_inferred_ingestion = False` via custom extension.
   - Preserves discrete tiers (1_PRESCRIPTION, 2_DISPENSING, 3_ADMINISTRATION, 4_SELF_REPORT, 5_VERIFIED_INGESTION).
4. 4-Tier Decoupled Timestamps in FHIR:
   - effectiveDateTime: biological draw time.
   - issued: laboratory sign-off time.
   - Provenance.recorded: server arrival time.
   - Extension available_time: clinician visibility time.
5. Sovereign Hosting (DPDP Act 2023):
   - Cloudflare Edge & Zoho Cloud Indian Data Centers (Chennai & Mumbai). Zero AWS dependencies.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field

from mind_dm.core.config import settings


class AbdmMilestone(str, Enum):
    """Ayushman Bharat Digital Mission (ABDM) Integration Milestones."""
    M1_ABHA_CREATION_LINKING = "M1_ABHA_CREATION_LINKING"
    M2_HEALTH_INFORMATION_PROVIDER = "M2_HEALTH_INFORMATION_PROVIDER"  # HIP
    M3_HEALTH_INFORMATION_USER = "M3_HEALTH_INFORMATION_USER"          # HIU


class AbdmConformanceStatus(str, Enum):
    """Conformance readiness status per statutory acceptance gate."""
    MAPPING_AND_CONFORMANCE_READY = "MAPPING_AND_CONFORMANCE_READY"
    SANDBOX_TESTING_ACTIVE = "SANDBOX_TESTING_ACTIVE"
    PRODUCTION_CERTIFIED_GATED = "PRODUCTION_CERTIFIED_GATED"


class FhirCoding(BaseModel):
    """FHIR Coding element."""
    system: str
    code: str
    display: str


class FhirCodeableConcept(BaseModel):
    """FHIR CodeableConcept element."""
    coding: List[FhirCoding]
    text: Optional[str] = None


class FhirReference(BaseModel):
    """FHIR Reference element."""
    reference: str
    display: Optional[str] = None


class FhirExtension(BaseModel):
    """FHIR Extension element."""
    url: str
    valueString: Optional[str] = None
    valueBoolean: Optional[bool] = None
    valueDecimal: Optional[float] = None
    valueDateTime: Optional[str] = None


class FhirMeta(BaseModel):
    """FHIR Meta element with NRCeS profile URLs."""
    versionId: str = "1"
    lastUpdated: str
    profile: List[str]


# ============================================================================
# NRCeS / ABDM Core Resource Representations
# ============================================================================

class FhirPatient(BaseModel):
    """NRCeS-aligned FHIR R4 Patient representation."""
    resourceType: str = "Patient"
    id: str
    meta: FhirMeta
    identifier: List[Dict[str, Any]]
    active: bool = True
    name: List[Dict[str, Any]]
    telecom: List[Dict[str, Any]]
    gender: str
    birthDate: str


class FhirObservation(BaseModel):
    """NRCeS-aligned FHIR R4 Observation representation."""
    resourceType: str = "Observation"
    id: str
    meta: FhirMeta
    status: str = "final"
    category: List[FhirCodeableConcept]
    code: FhirCodeableConcept
    subject: FhirReference
    effectiveDateTime: str  # Tier 1: Biological draw time
    issued: str             # Tier 2: Laboratory sign-off time
    performer: List[FhirReference]
    valueQuantity: Optional[Dict[str, Any]] = None
    valueString: Optional[str] = None
    interpretation: Optional[List[FhirCodeableConcept]] = None
    extension: Optional[List[FhirExtension]] = None


class FhirMedicationStatement(BaseModel):
    """NRCeS-aligned FHIR R4 MedicationStatement representation."""
    resourceType: str = "MedicationStatement"
    id: str
    meta: FhirMeta
    status: str = "active"
    medicationCodeableConcept: FhirCodeableConcept
    subject: FhirReference
    effectiveDateTime: str
    dateAsserted: str
    informationSource: FhirReference
    dosage: List[Dict[str, Any]]
    extension: List[FhirExtension]  # Carries 5-tier semantics & is_inferred_ingestion=False


class FhirProvenance(BaseModel):
    """NRCeS-aligned FHIR R4 Provenance representation."""
    resourceType: str = "Provenance"
    id: str
    meta: FhirMeta
    target: List[FhirReference]
    recorded: str  # Tier 3: Server arrival time
    agent: List[Dict[str, Any]]
    signature: Optional[List[Dict[str, Any]]] = None
    extension: Optional[List[FhirExtension]] = None


class FhirBundleEntry(BaseModel):
    """FHIR Bundle entry wrapper."""
    fullUrl: str
    resource: Dict[str, Any]


class FhirBundle(BaseModel):
    """NRCeS-aligned FHIR R4 Document / Collection Bundle."""
    resourceType: str = "Bundle"
    id: str
    meta: FhirMeta
    identifier: Dict[str, Any]
    type: str = "document"  # OPConsultNote document bundle
    timestamp: str
    total: Optional[int] = None
    entry: List[FhirBundleEntry]


# ============================================================================
# ABDM Gateway Communication Models
# ============================================================================

class AbdmStatusResponse(BaseModel):
    """ABDM milestone readiness, implementation guide version, and statutory disclaimer."""
    implementation_guide: str = "NRCeS NDHM FHIR R4 Implementation Guide v0.1.0"
    conformance_status: AbdmConformanceStatus = AbdmConformanceStatus.MAPPING_AND_CONFORMANCE_READY
    is_official_nha_certified: bool = False
    statutory_gate_notice: str = (
        "STATUTORY ACCEPTANCE GATE: Mappings and conformance tests verified against NRCeS schemas. "
        "Official ABDM Stage 1-3 certification requires formal NHA Sandbox Bridge testing and clinical partner MOU."
    )
    supported_milestones: List[str] = Field(
        default_factory=lambda: [
            "M1: ABHA Creation, Verification & Linking",
            "M2: Health Information Provider (HIP) Discovery & Data Transfer",
            "M3: Health Information User (HIU) Consent & Health Data Exchange",
        ]
    )
    sovereign_hosting_region: str = (
        "Cloudflare Edge (India PoPs) & Zoho Cloud (Chennai/Mumbai Sovereign Data Centers)"
    )
    disclaimer: str = settings.NON_DEVICE_CDS_DISCLAIMER


class AbhaVerificationRequest(BaseModel):
    """Request to verify or lookup an ABHA address or 14-digit number."""
    abha_id: str = Field(..., description="14-digit ABHA number or ABHA address (e.g., patient@abdm)")


class AbhaVerificationResponse(BaseModel):
    """Verification outcome of an ABHA query."""
    abha_id: str
    is_valid_format: bool
    verification_status: str
    abha_number: Optional[str] = None
    abha_address: Optional[str] = None
    kyc_status: str
    auth_methods: List[str]
    message: str


class HipDiscoveryRequest(BaseModel):
    """HIP patient discovery query from ABDM Gateway."""
    patient_phone: str = Field(..., description="E.164 patient phone number")
    patient_name: Optional[str] = None
    gender: Optional[str] = None
    year_of_birth: Optional[int] = None


class HipDiscoveryResponse(BaseModel):
    """HIP patient match response."""
    matched: bool
    patient_reference: Optional[str] = None
    display_name: Optional[str] = None
    care_contexts: List[Dict[str, str]]
    message: str


class FhirValidationRequest(BaseModel):
    """Payload to validate a FHIR resource or bundle against NRCeS profiles."""
    resource: Dict[str, Any]


class FhirValidationResponse(BaseModel):
    """Validation report against NRCeS FHIR profiles."""
    is_valid: bool
    profile_checked: str
    issues_detected: List[str]
    message: str
