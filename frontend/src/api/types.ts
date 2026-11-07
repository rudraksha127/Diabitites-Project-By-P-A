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
