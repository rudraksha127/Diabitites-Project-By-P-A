/**
 * Typed API Client for MIND-DM Web Applications.
 * Manages request correlation tracking, RFC 7807 error parsing, and typed responses.
 */

import { DuplicateCandidate, HealthStatus, Patient, PatientTimeline, ProblemDetails, RouteEntry, SystemInfo } from './types';

export class ApiError extends Error {
  public problem: ProblemDetails;

  constructor(problem: ProblemDetails) {
    super(problem.detail || problem.title);
    this.name = 'ApiError';
    this.problem = problem;
  }
}

export class MindDmApiClient {
  private baseUrl: string;
  private token: string | null;

  constructor(baseUrl: string = '', token: string | null = null) {
    this.baseUrl = baseUrl.replace(/\/$/, '');
    this.token = token;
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
}

export const apiClient = new MindDmApiClient();
