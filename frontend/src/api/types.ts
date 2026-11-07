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
