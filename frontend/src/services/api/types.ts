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

// ----------------------------------------------------------------------------
// Patient Registry & Longitudinal Timeline Types (V2-P38)
// ----------------------------------------------------------------------------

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

// ---------------------------------------------------------------------------
// Clinician Dashboard, Review Queue & Non-Device CDS (V2-P40)
// ---------------------------------------------------------------------------

export type ReviewQueuePriority =
  | 'HIGH_PRIORITY_REVIEW'
  | 'ELEVATED_CARE_COORDINATION'
  | 'ROUTINE_MONITORING'
  | 'DATA_SUFFICIENCY_DEFICIT'
  | 'UNEVALUATED_NEW_PATIENT';

export type ClinicalTier = 'GREEN' | 'AMBER' | 'RED' | 'ABSTAINED' | 'NO_DATA';

export type DataFreshnessCategory =
  | 'FRESH_UNDER_90D'
  | 'MODERATE_90_180D'
  | 'STALE_OVER_180D'
  | 'CRITICAL_STALE'
  | 'NO_RECORDS';

export type SufficiencyStatus =
  | 'SUFFICIENT'
  | 'SPARSE_DATA'
  | 'STALE_DATA'
  | 'INSUFFICIENT_SPAN'
  | 'MISSING_BASELINE_HBA1C'
  | 'NO_DATA';

export type QueueItemStatus =
  | 'SCHEDULED'
  | 'CHECKED_IN'
  | 'IN_WAITING_ROOM'
  | 'IN_CONSULTATION'
  | 'COMPLETED';

export interface QueueItem {
  queue_id: string;
  patient_id: string;
  tenant_id: string;
  uhid: string;
  full_name: string;
  year_of_birth: number;
  age: number;
  biological_sex: string;
  phone_masked: string;
  appointment_time: string;
  queue_status: QueueItemStatus;
  priority: ReviewQueuePriority;
  clinical_tier: ClinicalTier;
  calibrated_risk_score?: number | null;
  is_calibrated: boolean;
  is_diagnostic: boolean;
  freshness_days?: number | null;
  freshness_category: DataFreshnessCategory;
  data_sufficiency_status: SufficiencyStatus;
  abstention_reason?: string | null;
  approved_clinical_reason: string;
  recommended_pathway: string;
  last_hba1c?: number | null;
  last_egfr?: number | null;
  last_bp?: string | null;
  active_medications_count: number;
  has_quarantine_items?: boolean;
}

export interface ReviewQueueSummary {
  total_in_queue: number;
  high_priority_count: number;
  elevated_coordination_count: number;
  routine_monitoring_count: number;
  data_deficit_count: number;
  completed_count: number;
}

export interface ReviewQueueResponse {
  tenant_id: string;
  generated_at: string;
  summary: ReviewQueueSummary;
  items: QueueItem[];
  regulatory_classification: string;
  is_diagnostic: boolean;
  statutory_disclaimer: string;
}

export interface TrajectoryGlance {
  latest_hba1c?: number | null;
  baseline_hba1c?: number | null;
  hba1c_delta?: number | null;
  latest_hba1c_date?: string | null;
  latest_egfr?: number | null;
  latest_egfr_date?: string | null;
  egfr_slope_24m?: number | null;
  latest_bp?: string | null;
  mean_sbp_90d?: number | null;
  adherence_pdc_180d?: number | null;
  adherence_gap_detected: boolean;
  freshness_category: DataFreshnessCategory;
}

export interface CdsDisposition {
  delivery_status: string;
  clinical_tier: ClinicalTier;
  calibrated_risk_score?: number | null;
  conformal_prediction_set: number[];
  conformal_confidence_level: number;
  coverage_guarantee: string;
  is_sufficient: boolean;
  abstention_reasons: string[];
  approved_reasons: string[];
  actionable_checklist: string[];
  is_diagnostic: boolean;
  statutory_watermark: string;
}

export interface ActiveMedicationSummary {
  drug_concept_id: string;
  brand_or_molecule_name: string;
  dosage_and_frequency: string;
  evidence_tier: string;
  is_inferred_ingestion: boolean;
  start_date: string;
  days_of_supply?: number | null;
}

export interface RecentLabSummary {
  observation_id: string;
  test_name: string;
  canonical_value: number;
  canonical_unit: string;
  effective_time: string;
  recorded_time: string;
  lab_facility_name: string;
  is_abnormal: boolean;
}

export interface PreVisitSummary {
  patient_id: string;
  tenant_id: string;
  uhid: string;
  full_name: string;
  age: number;
  biological_sex: string;
  phone_masked: string;
  abha_id?: string | null;
  primary_diabetologist: string;
  generated_at: string;
  trajectory_glance: TrajectoryGlance;
  cds_disposition: CdsDisposition;
  active_regimens: ActiveMedicationSummary[];
  recent_labs: RecentLabSummary[];
  has_quarantine_records: boolean;
  regulatory_classification: string;
  is_diagnostic: boolean;
  statutory_disclaimer: string;
}

export interface CdsAcknowledgeRequest {
  disposition: string;
  clinical_rationale?: string;
}

export interface CdsAcknowledgeResponse {
  warning_id: string;
  status: string;
  acknowledged_by: string;
  timestamp: string;
  audit_id: string;
}

// ---------------------------------------------------------------------------
// Clinical Review, Followup & Audit Types (V2-P41)
// ---------------------------------------------------------------------------

export type ClinicalReviewDisposition =
  | 'ACKNOWLEDGED'
  | 'DEFERRED'
  | 'DISMISSED'
  | 'OVERRIDDEN';

export type ClinicalReviewStatus =
  | 'PENDING_REVIEW'
  | 'COMPLETED'
  | 'DEFERRED_PENDING_LABS'
  | 'DISMISSED'
  | 'OVERRIDDEN';

export type FollowupInterval =
  | 'WEEKS_2'
  | 'MONTH_1'
  | 'MONTHS_3'
  | 'MONTHS_6'
  | 'ROUTINE_ANNUAL'
  | 'AS_NEEDED_PRN';

export type FollowupActionItem =
  | 'ORDER_REPEAT_HBA1C'
  | 'ORDER_RENAL_PROFILE'
  | 'ORDER_LIPID_PANEL'
  | 'MEDICATION_ADHERENCE_COUNSELING'
  | 'DIETITIAN_NUTRITION_REFERRAL'
  | 'OPHTHALMOLOGY_FUNDUS_EXAM'
  | 'DIABETIC_FOOT_ASSESSMENT'
  | 'HOME_GLUCOSE_MONITORING_SMBG'
  | 'LIFESTYLE_EXERCISE_GUIDANCE';

export interface ModelOutputSnapshot {
  evaluation_id: string;
  model_version: string;
  clinical_tier: ClinicalTier;
  calibrated_risk_score?: number | null;
  conformal_prediction_set: number[];
  conformal_confidence_level: number;
  data_sufficiency_status: SufficiencyStatus;
  approved_explanation: string;
  recommended_pathway: string;
  evaluated_at: string;
  is_diagnostic: boolean;
  statutory_disclaimer: string;
}

export interface HumanClinicalAction {
  disposition: ClinicalReviewDisposition;
  clinician_id: string;
  clinician_name: string;
  clinician_registration_no?: string | null;
  clinical_rationale?: string | null;
  clinical_impression_notes?: string | null;
  followup_interval: FollowupInterval;
  followup_actions: FollowupActionItem[];
  recorded_at: string;
  client_ip?: string | null;
}

export interface ClinicalReviewRecord {
  review_id: string;
  tenant_id: string;
  patient_id: string;
  status: ClinicalReviewStatus;
  model_snapshot: ModelOutputSnapshot;
  human_action: HumanClinicalAction;
  provenance_hash: string;
  audit_id: string;
  is_diagnostic: boolean;
  statutory_watermark: string;
}

export interface RecordReviewDispositionRequest {
  patient_id: string;
  evaluation_id?: string | null;
  disposition: ClinicalReviewDisposition;
  clinical_rationale?: string | null;
  clinical_impression_notes?: string | null;
  followup_interval?: FollowupInterval;
  followup_actions?: FollowupActionItem[];
}

export interface ClinicalReviewResponse {
  review: ClinicalReviewRecord;
  is_diagnostic: boolean;
  statutory_disclaimer: string;
}

export interface ClinicalReviewExportReport {
  report_id: string;
  tenant_id: string;
  patient_id: string;
  uhid: string;
  full_name: string;
  review_id: string;
  status: ClinicalReviewStatus;
  model_snapshot: ModelOutputSnapshot;
  human_action: HumanClinicalAction;
  generated_at: string;
  signoff_statement: string;
  is_diagnostic: boolean;
  statutory_disclaimer: string;
}

// ---------------------------------------------------------------------------
// Patient Contribution PWA Types (V2-P42)
// ---------------------------------------------------------------------------

export type GlucoseMealContext =
  | 'FASTING'
  | 'POST_PRANDIAL_2H'
  | 'RANDOM'
  | 'PRE_MEAL'
  | 'BEDTIME';

export type AdherenceStatus =
  | 'TAKEN_AS_PRESCRIBED'
  | 'MISSED_DOSE'
  | 'MODIFIED_DOSE'
  | 'SIDE_EFFECT_SKIPPED';

export type DocumentType =
  | 'LAB_REPORT_PDF'
  | 'PRESCRIPTION_SCAN'
  | 'GLUCOSE_LOG_IMAGE'
  | 'OTHER_DOCUMENT';

export type DocumentReviewStatus =
  | 'PENDING_CLINICAL_REVIEW'
  | 'VERIFIED_BY_CLINICIAN'
  | 'DISMISSED_NOT_RELEVANT';

export interface PatientVitalsReadingCreate {
  patient_id: string;
  recorded_time?: string | null;
  glucose_mg_dl?: number | null;
  meal_context?: GlucoseMealContext | null;
  systolic_bp?: number | null;
  diastolic_bp?: number | null;
  pulse_bpm?: number | null;
  weight_kg?: number | null;
  symptoms?: string | null;
}

export interface PatientVitalsReadingResponse {
  reading_id: string;
  patient_id: string;
  tenant_id: string;
  recorded_time: string;
  created_at: string;
  glucose_mg_dl?: number | null;
  meal_context?: GlucoseMealContext | null;
  systolic_bp?: number | null;
  diastolic_bp?: number | null;
  pulse_bpm?: number | null;
  weight_kg?: number | null;
  symptoms?: string | null;
  source: string;
  is_certified_lab: boolean;
  review_status: DocumentReviewStatus;
  statutory_notice: string;
}

export interface PatientAdherenceLogCreate {
  patient_id: string;
  medication_name: string;
  scheduled_time?: string | null;
  actual_taken_time?: string | null;
  adherence_status: AdherenceStatus;
  dose_taken_mg?: number | null;
  reason_if_missed?: string | null;
  side_effects_reported?: string | null;
}

export interface PatientAdherenceLogResponse {
  log_id: string;
  patient_id: string;
  tenant_id: string;
  medication_name: string;
  scheduled_time: string;
  actual_taken_time?: string | null;
  adherence_status: AdherenceStatus;
  dose_taken_mg?: number | null;
  reason_if_missed?: string | null;
  side_effects_reported?: string | null;
  evidence_tier: string;
  is_inferred_ingestion: boolean;
  created_at: string;
}

export interface PatientDocumentUploadCreate {
  patient_id: string;
  document_name: string;
  document_type: DocumentType;
  mime_type: string;
  file_bytes_base64: string;
  lab_date?: string | null;
  notes?: string | null;
}

export interface PatientDocumentResponse {
  document_id: string;
  patient_id: string;
  tenant_id: string;
  document_name: string;
  document_type: DocumentType;
  mime_type: string;
  file_size_bytes: number;
  sha256_checksum: string;
  uploaded_at: string;
  review_status: DocumentReviewStatus;
  clinical_notes?: string | null;
  statutory_notice: string;
}

export interface DpdpConsentPreferences {
  purpose_a_direct_care: boolean;
  purpose_b_testing_reminders: boolean;
  purpose_c_research_anonymized: boolean;
  caregiver_access_permitted: boolean;
  caregiver_name?: string | null;
  caregiver_phone_masked?: string | null;
  last_updated_at: string;
  notice: string;
}

export interface UpdateConsentRequest {
  purpose_b_testing_reminders: boolean;
  purpose_c_research_anonymized: boolean;
  caregiver_access_permitted: boolean;
  caregiver_name?: string | null;
  caregiver_phone_e164?: string | null;
}

export interface ActivePrescriptionView {
  medication_name: string;
  dosage: string;
  frequency: string;
  route: string;
  prescribed_by: string;
  instructions?: string | null;
  is_active: boolean;
}

export interface PatientPortalOverviewResponse {
  patient_id: string;
  tenant_id: string;
  full_name: string;
  uhid: string;
  age: number;
  gender: string;
  primary_diabetologist: string;
  recent_readings: PatientVitalsReadingResponse[];
  active_prescriptions: ActivePrescriptionView[];
  recent_adherence_logs: PatientAdherenceLogResponse[];
  recent_documents: PatientDocumentResponse[];
  consent_preferences: DpdpConsentPreferences;
  upcoming_followup?: string | null;
  statutory_disclaimer: string;
}

// ============================================================================
// Model Inference & Shadow Mode Types (V2-P43)
// ============================================================================

export type ModelOperationalMode = 'SHADOW_MODE' | 'LIVE_PILOT';
export type ConcordanceStatus = 'CONCORDANT' | 'DISCORDANT' | 'PENDING_REVIEW' | 'N_A_ABSTAINED';

export interface PinnedModelMetadata {
  model_name: string;
  model_version: string;
  hyperparameter_hash: string;
  architecture_family: string;
  calibration_method: string;
  calibration_temperature: number;
  conformal_alpha: number;
  conformal_coverage_guarantee_pct: number;
  conformal_quantile: number;
  cutoff_thresholds: {
    red_alert: number;
    amber_lower: number;
    green_upper: number;
  };
  feature_count: number;
  feature_names: string[];
  regulatory_classification: string;
  operational_mode: ModelOperationalMode;
  is_circuit_breaker_active: boolean;
  sovereign_hosting_region: string;
}

export interface FeatureVectorInput {
  age?: number;
  gender?: number;
  systolic_bp?: number;
  diastolic_bp?: number;
  baseline_hba1c?: number;
  mean_fasting_glucose?: number;
  std_fasting_glucose?: number;
  hba1c_drift_pre_index?: number;
  pre_index_visit_count?: number;
  mean_inter_visit_days?: number;
  has_metformin?: number;
  has_sglt2i?: number;
  has_agi?: number;
  has_su?: number;
  has_insulin?: number;
  has_dpp4i?: number;
  polypharmacy_count?: number;
  pdc_adherence_180d?: number;
  adherence_binary_80?: number;
  adherence_posterior_mean?: number;
  adherence_posterior_var?: number;
  adherence_ci_width_95?: number;
  is_primary_non_adherent?: number;
  tier1_prescription_count?: number;
  tier2_dispensing_count?: number;
  tier3_administration_count?: number;
  tier4_self_report_count?: number;
  tier5_verified_ingestion_count?: number;
  total_medication_events?: number;
  weighted_evidence_score?: number;
  dispense_to_prescription_ratio?: number;
  self_report_to_dispense_ratio?: number;
  semantic_tier_entropy?: number;
  recency_days_med_event?: number;
  regimen_tenure_days?: number;
  medication_switch_count?: number;
}

export interface FeatureAttributionGlance {
  feature_name: string;
  feature_value: number;
  importance_weight: number;
  observational_interpretation: string;
}

export interface InferencePredictionResponse {
  evaluation_id: string;
  patient_id: string;
  model_version: string;
  calibrated_risk_score: number;
  uncalibrated_risk_score: number;
  clinical_tier: 'RED' | 'AMBER' | 'GREEN' | 'ABSTAINED';
  conformal_prediction_set: number[];
  conformal_confidence_level: number;
  is_conformal_singleton: boolean;
  is_sufficient: boolean;
  data_sufficiency_status: 'SUFFICIENT' | 'SPARSE_DATA' | 'STALE_DATA';
  abstention_reasons: string[];
  approved_explanation: string;
  top_attributions: FeatureAttributionGlance[];
  latency_ms: number;
  is_fallback: boolean;
  fallback_reason?: string | null;
  shadow_mode: boolean;
  statutory_disclaimer: string;
  is_diagnostic: boolean;
}

export interface ShadowInferenceLogEntry {
  log_id: string;
  timestamp: string;
  tenant_id: string;
  pseudonymized_patient_id: string;
  model_version: string;
  feature_hash: string;
  calibrated_risk_score: number;
  clinical_tier: string;
  conformal_set: number[];
  latency_ms: number;
  is_fallback: boolean;
  shadow_mode: boolean;
  human_action?: string | null;
  concordance_status: ConcordanceStatus;
  zero_phi_verified: boolean;
}

export interface ConcordanceAnalyticsResponse {
  total_shadow_evaluations: number;
  evaluated_count: number;
  abstained_count: number;
  fallback_count: number;
  concordant_count: number;
  discordant_count: number;
  pending_review_count: number;
  concordance_rate_pct: number;
  mean_latency_ms: number;
  p95_latency_ms: number;
  circuit_breaker_active: boolean;
  operational_mode: ModelOperationalMode;
}



// ---------------------------------------------------------------------------
// NRCeS FHIR R4 & ABDM Interoperability Types (V2-P44)
// ---------------------------------------------------------------------------

export type AbdmConformanceStatus =
  | 'MAPPING_AND_CONFORMANCE_READY'
  | 'SANDBOX_CONNECTED'
  | 'OFFICIALLY_CERTIFIED'
  | 'NOT_APPLICABLE';

export type AbdmMilestone =
  | 'M1_ABHA_AUTHENTICATION'
  | 'M2_HIP_HEALTH_INFORMATION_PROVIDER'
  | 'M3_HIU_HEALTH_INFORMATION_USER';

export interface AbdmStatusResponse {
  implementation_guide: string;
  conformance_status: AbdmConformanceStatus;
  is_official_nha_certified: boolean;
  statutory_gate_notice: string;
  supported_milestones: string[];
  sovereign_hosting_region: string;
  disclaimer: string;
}

export interface AbhaVerificationRequest {
  abha_id: string;
}

export interface AbhaVerificationResponse {
  abha_id: string;
  is_valid_format: boolean;
  verification_status: string;
  abha_number?: string | null;
  abha_address?: string | null;
  kyc_status: string;
  auth_methods: string[];
  message: string;
}

export interface CareContextItem {
  care_context_reference: string;
  display: string;
}

export interface HipDiscoveryRequest {
  patient_phone: string;
  gender: string;
  year_of_birth: number;
}

export interface HipDiscoveryResponse {
  matched: boolean;
  patient_reference: string;
  display_name: string;
  care_contexts: CareContextItem[];
  message: string;
}

export interface FhirCoding {
  system: string;
  code: string;
  display: string;
}

export interface FhirCodeableConcept {
  coding: FhirCoding[];
  text?: string | null;
}

export interface FhirReference {
  reference: string;
  display?: string | null;
}

export interface FhirExtension {
  url: string;
  valueString?: string | null;
  valueBoolean?: boolean | null;
  valueDecimal?: number | null;
  valueDateTime?: string | null;
}

export interface FhirMeta {
  versionId: string;
  lastUpdated: string;
  profile: string[];
}

export interface FhirPatient {
  resourceType: 'Patient';
  id: string;
  meta: FhirMeta;
  identifier: any[];
  active: boolean;
  name: any[];
  telecom: any[];
  gender: string;
  birthDate: string;
}

export interface FhirObservation {
  resourceType: 'Observation';
  id: string;
  meta: FhirMeta;
  status: string;
  category: FhirCodeableConcept[];
  code: FhirCodeableConcept;
  subject: FhirReference;
  effectiveDateTime: string;
  issued: string;
  performer: FhirReference[];
  valueQuantity?: any | null;
  valueString?: string | null;
  extension?: FhirExtension[] | null;
}

export interface FhirMedicationStatement {
  resourceType: 'MedicationStatement';
  id: string;
  meta: FhirMeta;
  status: string;
  medicationCodeableConcept: FhirCodeableConcept;
  subject: FhirReference;
  effectiveDateTime: string;
  dateAsserted: string;
  informationSource: FhirReference;
  dosage: any[];
  extension: FhirExtension[];
}

export interface FhirBundleEntry {
  fullUrl: string;
  resource: Record<string, any>;
}

export interface FhirBundle {
  resourceType: 'Bundle';
  id: string;
  meta: FhirMeta;
  identifier: any;
  type: string;
  timestamp: string;
  total?: number | null;
  entry: FhirBundleEntry[];
}

export interface FhirValidationRequest {
  resource: Record<string, any>;
}

export interface FhirValidationResponse {
  is_valid: boolean;
  profile_checked: string;
  issues_detected: string[];
  message: string;
}
