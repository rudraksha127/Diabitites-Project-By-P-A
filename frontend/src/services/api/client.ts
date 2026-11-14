/**
 * Typed API Client for MIND-DM Web Applications.
 * Manages request correlation tracking, RFC 7807 error parsing, and typed responses.
 */

import {
  AbdmStatusResponse,
  AbhaVerificationRequest,
  AbhaVerificationResponse,
  CdsAcknowledgeResponse,
  ClinicalReviewExportReport,
  ClinicalReviewRecord,
  ClinicalReviewResponse,
  ConcordanceAnalyticsResponse,
  DpdpConsentPreferences,
  DuplicateCandidate,
  FeatureVectorInput,
  FhirBundle,
  FhirPatient,
  FhirValidationRequest,
  FhirValidationResponse,
  FieldMappingConfig,
  HealthStatus,
  HipDiscoveryRequest,
  HipDiscoveryResponse,
  ImportJob,
  ImportPreview,
  InferencePredictionResponse,
  MedicationEvent,
  Patient,
  PatientAdherenceLogCreate,
  PatientAdherenceLogResponse,
  PatientDocumentResponse,
  PatientDocumentUploadCreate,
  PatientMedicationLedger,
  PatientPortalOverviewResponse,
  PatientTimeline,
  PatientVitalsReadingCreate,
  PatientVitalsReadingResponse,
  PinnedModelMetadata,
  PreVisitSummary,
  ProblemDetails,
  QuarantinedRecord,
  QueueItem,
  RecordReviewDispositionRequest,
  ReviewQueueResponse,
  RouteEntry,
  ShadowInferenceLogEntry,
  SystemInfo,
  UpdateConsentRequest,
} from './types';

export class ApiError extends Error {
  public problem: ProblemDetails;

  constructor(problem: ProblemDetails) {
    super(problem.detail || problem.title);
    this.name = 'ApiError';
    this.problem = problem;
  }
}

// Pre-signed demo JWT for Dr. Rajesh Sharma (ROLE_CLINICIAN_RMP, tenant-apollo-mumbai)
export const DEFAULT_DEMO_CLINICIAN_TOKEN =
  'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c3Itcm1wLTAwMSIsImVtYWlsIjoiY2xpbmljaWFuQGFwb2xsby5pbiIsInRlbmFudF9pZCI6InRlbmFudC1hcG9sbG8tbXVtYmFpIiwicm9sZXMiOlsiUk9MRV9DTElOSUNJQU5fUk1QIl0sInBlcm1pc3Npb25zIjpbInBhdGllbnQ6Y3JlYXRlIiwibWVkaWNhdGlvbjpyZWFkIiwicGF0aWVudDp1cGRhdGUiLCJjZHM6ZXZhbHVhdGUiLCJvYnNlcnZhdGlvbjp3cml0ZSIsIm1lZGljYXRpb246d3JpdGUiLCJvYnNlcnZhdGlvbjpyZWFkIiwiZW5jb3VudGVyOmNyZWF0ZSIsInBhdGllbnQ6cmVhZCIsImVuY291bnRlcjpyZWFkIiwiZW5jb3VudGVyOnNpZ24iXSwibWZhX3ZlcmlmaWVkIjp0cnVlLCJqdGkiOiJqd3QtZmNhOGI2ZTEzMjc4NGQzMmEzNjNkMDI5ZTdlMDUyYjQiLCJpYXQiOjE3OTQxMTUyNTEsImV4cCI6MTgyNTY1MTI1MSwiaXNzIjoiaHR0cHM6Ly9hdXRoLm1pbmRkbS5pbnRlcm5hbCIsImF1ZCI6Imh0dHBzOi8vYXBpLm1pbmRkbS5pbnRlcm5hbCIsImlzX2JyZWFrX2dsYXNzIjpmYWxzZX0.XqkmgpkTFrkpZfiW9uoHO8yyaCd0MXzVvBSNm7Adpzc';

export class MindDmApiClient {
  private baseUrl: string;
  private token: string | null;

  constructor(baseUrl: string = '', token: string | null = null) {
    this.baseUrl = baseUrl.replace(/\/$/, '');
    this.token =
      token ||
      (typeof window !== 'undefined' ? localStorage.getItem('mind_dm_token') : null) ||
      DEFAULT_DEMO_CLINICIAN_TOKEN;
  }

  public setToken(token: string | null): void {
    this.token = token;
  }

  private generateRequestId(): string {
    return `req-fe-${Math.random().toString(36).substring(2, 10)}`;
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    const requestId = this.generateRequestId();

    const headers: Record<string, string> = {
      'Accept': 'application/json, application/problem+json',
      'X-Request-ID': requestId,
      ...(options.headers as Record<string, string> || {}),
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      if (response.status === 204) {
        return null as unknown as T;
      }

      const contentType = response.headers.get('content-type') || '';
      const isJson = contentType.includes('json');

      if (!response.ok) {
        if (isJson) {
          const problem = (await response.json()) as ProblemDetails;
          throw new ApiError(problem);
        } else {
          const text = await response.text();
          throw new ApiError({
            type: 'urn:mind-dm:error:unknown',
            title: 'HTTP Error',
            status: response.status,
            detail: text || response.statusText,
            error_code: `ERR-HTTP-${response.status}`,
            correlation_id: requestId,
            is_diagnostic: false,
          });
        }
      }

      return (await response.json()) as T;
    } catch (err: unknown) {
      if (err instanceof ApiError) {
        throw err;
      }
      throw new ApiError({
        type: 'urn:mind-dm:error:network-failure',
        title: 'Network Communication Error',
        status: 0,
        detail: (err as Error).message || 'Failed to communicate with MIND-DM API backend.',
        error_code: 'ERR-NET-001',
        correlation_id: requestId,
        is_diagnostic: false,
      });
    }
  }

  public async getHealth(): Promise<HealthStatus> {
    return this.request<HealthStatus>('/health');
  }

  public async getSystemInfo(): Promise<SystemInfo> {
    return this.request<SystemInfo>('/api/v1/system/info');
  }

  public async getRoutes(): Promise<RouteEntry[]> {
    return this.request<RouteEntry[]>('/api/v1/system/routes');
  }

  public async getPatients(query?: string): Promise<Patient[]> {
    const params = query ? `?q=${encodeURIComponent(query)}` : '';
    return this.request<Patient[]>(`/api/v1/patients${params}`);
  }

  public async getPatient(id: string): Promise<Patient> {
    return this.request<Patient>(`/api/v1/patients/${id}`);
  }

  public async getPatientTimeline(id: string): Promise<PatientTimeline> {
    return this.request<PatientTimeline>(`/api/v1/patients/${id}/timeline`);
  }

  public async getDuplicateCandidates(): Promise<DuplicateCandidate[]> {
    return this.request<DuplicateCandidate[]>('/api/v1/patients/duplicates/pending');
  }

  public async mergePatients(sourcePatientId: string, targetPatientId: string, reason: string): Promise<{ status: string }> {
    return this.request<{ status: string }>('/api/v1/patients/merge', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        source_patient_id: sourcePatientId,
        target_patient_id: targetPatientId,
        reason,
      }),
    });
  }

  // --------------------------------------------------------------------------
  // Medication Ledger & Imports (V2-P39)
  // --------------------------------------------------------------------------

  public async getPatientMedications(patientId: string, activeOnly: boolean = false): Promise<PatientMedicationLedger> {
    const params = activeOnly ? '?active_only=true' : '';
    return this.request<PatientMedicationLedger>(`/api/v1/patients/${patientId}/medications${params}`);
  }

  public async recordMedicationEvent(patientId: string, event: Record<string, any>): Promise<MedicationEvent> {
    return this.request<MedicationEvent>(`/api/v1/patients/${patientId}/medications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(event),
    });
  }

  public async previewMedicationImport(
    csvText: string,
    filename: string = 'import.csv',
    mapping?: FieldMappingConfig
  ): Promise<ImportPreview> {
    return this.request<ImportPreview>('/api/v1/medications/import/preview', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        csv_text: csvText,
        filename,
        field_mapping: mapping,
      }),
    });
  }

  public async executeMedicationImport(
    csvText: string,
    filename: string = 'import.csv',
    idempotencyKey?: string,
    mapping?: FieldMappingConfig
  ): Promise<ImportJob> {
    return this.request<ImportJob>('/api/v1/medications/import/execute', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        csv_text: csvText,
        filename,
        idempotency_key: idempotencyKey,
        field_mapping: mapping,
      }),
    });
  }

  public async listImportJobs(): Promise<ImportJob[]> {
    return this.request<ImportJob[]>('/api/v1/medications/import/jobs');
  }

  public async getImportJob(jobId: string): Promise<ImportJob> {
    return this.request<ImportJob>(`/api/v1/medications/import/jobs/${jobId}`);
  }

  public async reconcileQuarantineRecord(
    quarantineId: string,
    action: 'RECONCILE' | 'DISMISS',
    resolutionNote: string,
    correctedData?: Record<string, any>
  ): Promise<QuarantinedRecord> {
    return this.request<QuarantinedRecord>(`/api/v1/medications/quarantine/${quarantineId}/reconcile`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action,
        resolution_note: resolutionNote,
        corrected_data: correctedData,
      }),
    });
  }

  // ---------------------------------------------------------------------------
  // Clinician Dashboard & Review Queue (V2-P40)
  // ---------------------------------------------------------------------------

  public async getReviewQueue(params?: {
    priority?: string;
    freshness?: string;
    status?: string;
    search?: string;
  }): Promise<ReviewQueueResponse> {
    const searchParams = new URLSearchParams();
    if (params?.priority) searchParams.set('priority', params.priority);
    if (params?.freshness) searchParams.set('freshness', params.freshness);
    if (params?.status) searchParams.set('status', params.status);
    if (params?.search) searchParams.set('search', params.search);

    const query = searchParams.toString();
    const endpoint = query ? `/api/v1/dashboard/queue?${query}` : '/api/v1/dashboard/queue';
    return this.request<ReviewQueueResponse>(endpoint);
  }

  public async getPreVisitSummary(patientId: string): Promise<PreVisitSummary> {
    return this.request<PreVisitSummary>(`/api/v1/patients/${patientId}/pre-visit-summary`);
  }

  public async evaluateCds(patientId: string, force = false): Promise<any> {
    return this.request<any>('/api/v1/cds/evaluate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ patient_id: patientId, force_reevaluation: force }),
    });
  }

  public async acknowledgeCdsWarning(
    warningId: string,
    disposition: string,
    rationale?: string
  ): Promise<CdsAcknowledgeResponse> {
    return this.request<CdsAcknowledgeResponse>(`/api/v1/cds/warnings/${warningId}/ack`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ disposition, clinical_rationale: rationale }),
    });
  }

  public async updateQueueStatus(queueId: string, queueStatus: string): Promise<QueueItem> {
    return this.request<QueueItem>(`/api/v1/dashboard/queue/${queueId}/status`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ queue_status: queueStatus }),
    });
  }

  // ---------------------------------------------------------------------------
  // Clinical Review, Followup & Audit (V2-P41)
  // ---------------------------------------------------------------------------

  public async recordClinicalDisposition(
    payload: RecordReviewDispositionRequest
  ): Promise<ClinicalReviewResponse> {
    return this.request<ClinicalReviewResponse>('/api/v1/clinical/reviews/disposition', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  }

  public async getClinicalReview(reviewId: string): Promise<ClinicalReviewResponse> {
    return this.request<ClinicalReviewResponse>(`/api/v1/clinical/reviews/${reviewId}`);
  }

  public async listPatientClinicalReviews(patientId: string): Promise<ClinicalReviewRecord[]> {
    return this.request<ClinicalReviewRecord[]>(`/api/v1/patients/${patientId}/clinical-reviews`);
  }

  public async exportClinicalReviewReport(reviewId: string): Promise<ClinicalReviewExportReport> {
    return this.request<ClinicalReviewExportReport>(`/api/v1/clinical/reviews/${reviewId}/export`);
  }

  // ---------------------------------------------------------------------------
  // Patient Contribution PWA & Data Governance (V2-P42)
  // ---------------------------------------------------------------------------

  public async getPortalOverview(patientId?: string): Promise<PatientPortalOverviewResponse> {
    const endpoint = patientId ? `/api/v1/portal/overview?patient_id=${patientId}` : '/api/v1/portal/overview';
    return this.request<PatientPortalOverviewResponse>(endpoint);
  }

  public async recordPortalVitals(
    payload: PatientVitalsReadingCreate
  ): Promise<PatientVitalsReadingResponse> {
    return this.request<PatientVitalsReadingResponse>('/api/v1/portal/vitals', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  }

  public async listPortalVitals(patientId?: string): Promise<PatientVitalsReadingResponse[]> {
    const endpoint = patientId ? `/api/v1/portal/vitals?patient_id=${patientId}` : '/api/v1/portal/vitals';
    return this.request<PatientVitalsReadingResponse[]>(endpoint);
  }

  public async recordPortalAdherence(
    payload: PatientAdherenceLogCreate
  ): Promise<PatientAdherenceLogResponse> {
    return this.request<PatientAdherenceLogResponse>('/api/v1/portal/medications/adherence', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  }

  public async listPortalAdherence(patientId?: string): Promise<PatientAdherenceLogResponse[]> {
    const endpoint = patientId ? `/api/v1/portal/medications/adherence?patient_id=${patientId}` : '/api/v1/portal/medications/adherence';
    return this.request<PatientAdherenceLogResponse[]>(endpoint);
  }

  public async uploadPortalDocument(
    payload: PatientDocumentUploadCreate
  ): Promise<PatientDocumentResponse> {
    return this.request<PatientDocumentResponse>('/api/v1/portal/documents/upload', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  }

  public async listPortalDocuments(patientId?: string): Promise<PatientDocumentResponse[]> {
    const endpoint = patientId ? `/api/v1/portal/documents?patient_id=${patientId}` : '/api/v1/portal/documents';
    return this.request<PatientDocumentResponse[]>(endpoint);
  }

  public async getPortalConsent(patientId?: string): Promise<DpdpConsentPreferences> {
    const endpoint = patientId ? `/api/v1/portal/consent?patient_id=${patientId}` : '/api/v1/portal/consent';
    return this.request<DpdpConsentPreferences>(endpoint);
  }

  public async updatePortalConsent(
    payload: UpdateConsentRequest,
    patientId?: string
  ): Promise<DpdpConsentPreferences> {
    const endpoint = patientId ? `/api/v1/portal/consent?patient_id=${patientId}` : '/api/v1/portal/consent';
    return this.request<DpdpConsentPreferences>(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  }

  // ---------------------------------------------------------------------------
  // Model Serving & Shadow Mode (V2-P43)
  // ---------------------------------------------------------------------------

  public async getModelInfo(): Promise<PinnedModelMetadata> {
    return this.request<PinnedModelMetadata>('/api/v1/inference/model-info');
  }

  public async predictInference(payload: {
    patient_id?: string;
    custom_features?: FeatureVectorInput;
    shadow_mode?: boolean;
  }): Promise<InferencePredictionResponse> {
    return this.request<InferencePredictionResponse>('/api/v1/inference/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  }

  public async triggerShadowInference(payload: {
    patient_id?: string;
    custom_features?: FeatureVectorInput;
  }): Promise<InferencePredictionResponse> {
    return this.request<InferencePredictionResponse>('/api/v1/inference/shadow/trigger', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  }

  public async listShadowLogs(limit: number = 50, clinicalTier?: string): Promise<ShadowInferenceLogEntry[]> {
    const searchParams = new URLSearchParams();
    searchParams.set('limit', limit.toString());
    if (clinicalTier) searchParams.set('clinical_tier', clinicalTier);
    return this.request<ShadowInferenceLogEntry[]>(`/api/v1/inference/shadow/logs?${searchParams.toString()}`);
  }

  public async getShadowConcordance(): Promise<ConcordanceAnalyticsResponse> {
    return this.request<ConcordanceAnalyticsResponse>('/api/v1/inference/shadow/concordance');
  }

  public async toggleCircuitBreaker(active: boolean): Promise<{ status: string; circuit_breaker_active: boolean; message: string }> {
    return this.request<{ status: string; circuit_breaker_active: boolean; message: string }>('/api/v1/inference/circuit-breaker/toggle', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ active }),
    });
  }

  // ---------------------------------------------------------------------------
  // NRCeS FHIR R4 & ABDM Interoperability (V2-P44)
  // ---------------------------------------------------------------------------

  public async getAbdmStatus(): Promise<AbdmStatusResponse> {
    return this.request<AbdmStatusResponse>('/api/v1/interop/abdm/status');
  }

  public async exportFhirPatient(patientId: string): Promise<FhirPatient> {
    return this.request<FhirPatient>(`/api/v1/interop/fhir/patient/${patientId}`);
  }

  public async exportPatientFhirBundle(patientId: string): Promise<FhirBundle> {
    return this.request<FhirBundle>(`/api/v1/interop/fhir/patient/${patientId}/bundle`);
  }

  public async validateFhirResource(req: FhirValidationRequest): Promise<FhirValidationResponse> {
    return this.request<FhirValidationResponse>('/api/v1/interop/fhir/validate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req),
    });
  }

  public async verifyAbha(req: AbhaVerificationRequest): Promise<AbhaVerificationResponse> {
    return this.request<AbhaVerificationResponse>('/api/v1/interop/abdm/m1/verify-abha', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req),
    });
  }

  public async discoverHipPatient(req: HipDiscoveryRequest): Promise<HipDiscoveryResponse> {
    return this.request<HipDiscoveryResponse>('/api/v1/interop/abdm/m2/hip/discover', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req),
    });
  }
}

// Resolve API Base URL from Vite environment variable with safe fallback for dev proxy
const configuredBaseUrl = (typeof import.meta !== 'undefined' && (import.meta as unknown as { env?: { VITE_API_BASE_URL?: string } })?.env?.VITE_API_BASE_URL)
  ? ((import.meta as unknown as { env?: { VITE_API_BASE_URL?: string } })?.env?.VITE_API_BASE_URL as string).replace(/\/$/, '')
  : '';

export const apiClient = new MindDmApiClient(configuredBaseUrl);
