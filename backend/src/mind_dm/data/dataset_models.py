"""MIND-DM Dataset Domain & API Schemas.

Type-safe Pydantic models for catalog, aggregate clinical summaries,
paginated patient exploration, CGM time-series, encounters, medications,
and model benchmark results.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DatasetCatalogItem(BaseModel):
    """Metadata card for a registered clinical research dataset."""
    id: str = Field(..., description="Unique dataset identifier, e.g. SHANGHAI_T2DM")
    name: str = Field(..., description="Human-readable title")
    track: str = Field(..., description="Research track: Track A (CGM) or Track B (EHR/Outpatient)")
    version: str = Field(default="1.0.0")
    patient_count: int = Field(..., description="Total distinct patients")
    record_count: int = Field(..., description="Total observations/encounters")
    sampling_interval: str = Field(..., description="e.g. 15-minute intervals, episodic encounters")
    modalities: List[str] = Field(default_factory=list, description="Clinical data modalities")
    time_span: str = Field(..., description="Documented observation timeframe")
    doi: Optional[str] = None
    source_url: Optional[str] = None
    license: str = Field(default="CC BY 4.0")
    sovereignty: str = Field(default="De-identified / Sovereign Research Data")
    is_active: bool = True


class GlobalDatasetStats(BaseModel):
    """Global system-wide dataset summary across all cohorts."""
    total_datasets: int = 4
    total_patients: int = 76630
    total_records: int = 409576
    total_cgm_telemetry_points: int = 127982
    total_hospital_encounters: int = 101766
    total_medication_events: int = 179828
    track_a_patients: int = 112
    track_b_patients: int = 76518
    benchmarks_count: int = 10
    statutory_disclaimer: str = (
        "Non-Device CDS: Observational research data under DPDP Act 2023 & HIPAA Safe Harbor. "
        "Informational decision support only."
    )


class DatasetSummaryResponse(BaseModel):
    """Aggregated clinical and statistical distributions for a dataset."""
    dataset_id: str
    name: str
    patient_count: int
    record_count: int
    demographics: Dict[str, Any] = Field(default_factory=dict, description="Age, gender, race distributions")
    glycemic_metrics: Dict[str, Any] = Field(default_factory=dict, description="Mean glucose, HbA1c, TIR/TAR/TBR")
    medication_metrics: Dict[str, Any] = Field(default_factory=dict, description="Top compounds, tiers, adherence")
    clinical_outcomes: Dict[str, Any] = Field(default_factory=dict, description="Readmissions, mortality, etc.")
    quality_profile: Dict[str, Any] = Field(default_factory=dict, description="Data completeness, quality tiers")


class PatientSummaryItem(BaseModel):
    """Glanceable patient item for paginated data tables."""
    patient_id: str
    dataset_id: str
    gender: Optional[str] = None
    age: Optional[Any] = None
    record_count: int = 0
    glycemic_summary: Optional[str] = None
    primary_metric: Optional[str] = None
    risk_level: Optional[str] = None
    first_activity: Optional[str] = None
    last_activity: Optional[str] = None


class PaginatedPatientsResponse(BaseModel):
    """Paginated patient response for dataset exploration tables."""
    dataset_id: str
    total_patients: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool
    patients: List[PatientSummaryItem]


class CgmTelemetryPoint(BaseModel):
    """Single or aggregated CGM telemetry observation."""
    timestamp: str
    glucose_value: float
    glucose_min: Optional[float] = None
    glucose_max: Optional[float] = None
    sample_count: Optional[int] = None
    rate_of_change: Optional[float] = None
    quality_tier: Optional[str] = None
    is_pisa_artefact: Optional[bool] = None


class PatientTimeseriesResponse(BaseModel):
    """Complete or downsampled CGM time-series stream for graphing."""
    dataset_id: str
    patient_id: str
    resolution: str = Field(default="raw", description="raw, 1h, or 1d")
    total_points: int
    mean_glucose: float
    std_glucose: float
    tir_pct: float = Field(..., description="Time-in-Range (70-180 mg/dL)")
    tar_pct: float = Field(..., description="Time-above-Range (>180 mg/dL)")
    tbr_pct: float = Field(..., description="Time-below-Range (<70 mg/dL)")
    series: List[CgmTelemetryPoint]


class EncounterItem(BaseModel):
    """Encounter observation record."""
    encounter_id: str
    patient_id: str
    admit_time: Optional[str] = None
    discharge_time: Optional[str] = None
    length_of_stay_days: Optional[float] = None
    num_lab_procedures: Optional[int] = None
    num_medications: Optional[int] = None
    diag_1: Optional[str] = None
    diag_2: Optional[str] = None
    diag_3: Optional[str] = None
    readmitted: Optional[str] = None
    readmission_30d: Optional[int] = None
    details: Dict[str, Any] = Field(default_factory=dict)


class MedicationItem(BaseModel):
    """Medication administration or prescription record."""
    event_id: str
    patient_id: str
    encounter_id: Optional[str] = None
    medication_name: str
    regimen_status: Optional[str] = None
    change_type: Optional[str] = None
    event_time: Optional[str] = None
    semantic_tier: Optional[str] = None


class BenchmarkSummaryItem(BaseModel):
    """Summary of model evaluation or benchmark manifest."""
    benchmark_id: str
    title: str
    phase: str
    generated_at: str
    key_metrics: Dict[str, Any]
    summary_findings: Dict[str, Any]
