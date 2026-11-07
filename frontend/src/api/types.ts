/**
 * MIND-DM TypeScript API Type Definitions.
 * Conforms to OpenAPI 3.1.0 and RFC 7807 specifications.
 */

export interface InvalidParam {
  name: string;
  reason: string;
}

export interface ProblemDetails {
  type: string;
  title: string;
  status: number;
  detail: string;
  instance?: string;
  error_code: string;
  correlation_id?: string;
  invalid_params?: InvalidParam[];
  is_diagnostic: boolean;
}

export interface HealthStatus {
  status: string;
  timestamp: string;
  version: string;
  environment: string;
}

export interface SystemInfo {
  name: string;
  version: string;
  environment: string;
  regulatory_classification: string;
  is_diagnostic: boolean;
  sovereign_region: string;
  privacy_compliance: string[];
  disclaimer: string;
}

export interface RouteEntry {
  method: string;
  path: string;
  controller: string;
  required_roles: string[];
  policy_id: string;
  rate_limit: string;
  idempotency: boolean;
  data_class: string;
}

export type UserRole =
  | 'ROLE_CLINICIAN_RMP'
  | 'ROLE_CARE_COORDINATOR'
  | 'ROLE_CLINIC_ADMIN'
  | 'ROLE_RESEARCH_STEWARD'
  | 'ROLE_PLATFORM_OPERATOR'
  | 'PUBLIC';

export interface Patient {
  id: string;
  tenant_id: string;
  full_name: string;
  uhid: string;
  abha_id?: string | null;
  primary_diabetologist: string;
  year_of_birth: number;
  biological_sex: 'M' | 'F' | 'O';
  phone_masked: string;
  status: 'ACTIVE' | 'MERGED' | 'INACTIVE';
  merged_into_id?: string | null;
  created_at: string;
  updated_at: string;
}

export interface DuplicateCandidate {
  candidate_id: string;
  tenant_id: string;
  patient_a: Patient;
  patient_b: Patient;
  match_type: 'DETERMINISTIC_PHONE_YOB' | 'PROBABILISTIC_NAME_AGE';
  confidence_score: number;
  status: 'PENDING_REVIEW' | 'MERGED' | 'DISMISSED';
  detected_at: string;
}

export interface TimelineEvent {
  event_id: string;
  patient_id: string;
  event_type: 'LAB_OBSERVATION' | 'VITAL_SIGN' | 'MEDICATION_EVENT' | 'ENCOUNTER_NOTE';
  observation_code: string;
  observation_name: string;
  raw_value: string;
  raw_unit: string;
  canonical_value: number;
  canonical_unit: string;
  source_system: string;
  source_lab_name: string;
  source_artifact_sha256: string;
  effective_time: string;
  recorded_time: string;
  received_time: string;
  available_time: string;
  days_since_observation: number;
  freshness_status: 'CURRENT' | 'MODERATE' | 'STALE';
  is_out_of_bounds: boolean;
}

export interface PatientTimeline {
  patient_id: string;
  uhid: string;
  full_name: string;
  total_events: number;
  events: TimelineEvent[];
  is_diagnostic_device: boolean;
  disclaimer: string;
}

// ----------------------------------------------------------------------------
// Medication Ledger & Import Types (V2-P39)
// ----------------------------------------------------------------------------

export type MedicationEventType =
  | 'PRESCRIPTION_ORDER'
  | 'REGIMEN_START'
  | 'DOSE_CHANGE'
  | 'DISCONTINUATION'
  | 'DISPENSING'
  | 'ADMINISTRATION'
  | 'SELF_REPORT'
  | 'ADHERENCE_INSTRUMENT';

export type MedicationEvidenceTier =
  | '1_PRESCRIPTION'
  | '2_DISPENSING'
  | '3_ADMINISTRATION'
  | '4_SELF_REPORT'
  | '5_VERIFIED_INGESTION';

export interface DecoupledTimestamps {
  effective_time: string;
  recorded_time: string;
  received_time: string;
  available_time: string;
}

export interface MedicationEvent {
  event_id: string;
  patient_id: string;
  tenant_id: string;
  medication_name: string;
  brand_name?: string | null;
  rxnorm_cui?: string | null;
  atc_code?: string | null;
  drug_class?: string | null;
  event_type: MedicationEventType;
  evidence_tier: MedicationEvidenceTier;
  timestamps: DecoupledTimestamps;
  dose?: number | null;
  dose_unit?: string | null;
  frequency?: string | null;
  route?: string | null;
  duration_days?: number | null;
  source_system: string;
  prescriber_name?: string | null;
  prescriber_reg_no?: string | null;
  reason_for_change?: string | null;
  is_active: boolean;
  is_inferred_ingestion: boolean;
  confidence_score: number;
  provenance_hash: string;
  import_job_id?: string | null;
  idempotency_key: string;
  created_at: string;
  is_diagnostic: boolean;
}

export interface PatientMedicationLedger {
  patient_id: string;
  tenant_id: string;
  total_events: number;
  active_regimens_count: number;
  events: MedicationEvent[];
  is_diagnostic: boolean;
  statutory_disclaimer: string;
}

export interface FieldMappingConfig {
  patient_id_column: string;
  medication_name_column: string;
  event_type_column: string;
  effective_date_column: string;
  dose_column?: string;
  dose_unit_column?: string;
  frequency_column?: string;
  route_column?: string;
  source_system_column?: string;
  brand_name_column?: string;
}

export interface QuarantinedRecord {
  quarantine_id: string;
  job_id: string;
  row_index: number;
  patient_identifier?: string | null;
  raw_payload: Record<string, any>;
  reason_code: string;
  diagnostic_message: string;
  status: 'PENDING_REVIEW' | 'RECONCILED' | 'DISMISSED';
  reconciled_by?: string | null;
  reconciled_at?: string | null;
  resolution_note?: string | null;
  created_at: string;
}

export interface ImportPreview {
  filename: string;
  file_hash_sha256: string;
  detected_columns: string[];
  suggested_mapping: FieldMappingConfig;
  total_rows_detected: number;
  valid_rows_count: number;
  duplicate_rows_count: number;
  quarantine_rows_count: number;
  sample_valid_rows: Record<string, any>[];
  sample_quarantine_rows: Record<string, any>[];
  is_diagnostic: boolean;
}

export interface ImportJob {
  job_id: string;
  tenant_id: string;
  filename: string;
  file_hash_sha256: string;
  idempotency_key: string;
  status: 'PENDING' | 'PREVIEWED' | 'COMPLETED' | 'FAILED' | 'PARTIALLY_QUARANTINED';
  total_rows: number;
  imported_count: number;
  duplicate_count: number;
  quarantined_count: number;
  quarantined_records: QuarantinedRecord[];
  created_by: string;
  created_at: string;
  completed_at?: string | null;
  error_summary?: string | null;
  is_diagnostic: boolean;
}
