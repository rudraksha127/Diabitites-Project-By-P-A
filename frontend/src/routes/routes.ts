/**
 * Authoritative Application Route Inventory and Sitemap.
 * Conforms to docs/ui/V2-P07_SITEMAP_AND_INFORMATION_ARCHITECTURE.md.
 */

import { UserRole } from '../api/types';

export interface AppRoute {
  id: string;
  path: string;
  title: string;
  section: 'Public' | 'Clinician' | 'Ingestion' | 'Admin';
  allowedRoles: UserRole[];
  description: string;
}

export const APP_ROUTES: AppRoute[] = [
  // Public & Authentication Boundary
  {
    id: 'PG-AUTH-01',
    path: '/login',
    title: 'Login',
    section: 'Public',
    allowedRoles: ['PUBLIC'],
    description: 'Identity Authentication with Email/Password & TOTP',
  },
  {
    id: 'PG-AUTH-02',
    path: '/mfa-enroll',
    title: 'MFA Enrollment',
    section: 'Public',
    allowedRoles: ['PUBLIC'],
    description: 'TOTP Authenticator Application Pairing',
  },
  {
    id: 'PG-PUB-01',
    path: '/terms-and-privacy',
    title: 'Privacy Notice',
    section: 'Public',
    allowedRoles: ['PUBLIC'],
    description: 'DPDP Act 2023 Statutory Privacy Notice & Terms',
  },

  // Clinician & Care Coordinator Workspaces
  {
    id: 'PG-CLN-01',
    path: '/:tenantSlug/dashboard',
    title: 'Outpatient Roster',
    section: 'Clinician',
    allowedRoles: ['ROLE_CLINICIAN_RMP', 'ROLE_CARE_COORDINATOR'],
    description: 'Outpatient Queue & Consultation Roster',
  },
  {
    id: 'PG-PAT-01',
    path: '/:tenantSlug/patients',
    title: 'Patient Directory',
    section: 'Clinician',
    allowedRoles: ['ROLE_CLINICIAN_RMP', 'ROLE_CARE_COORDINATOR'],
    description: 'Patient Master Directory & Search',
  },
  {
    id: 'PG-PAT-03',
    path: '/:tenantSlug/patients/:patientId/timeline',
    title: 'Longitudinal Workspace',
    section: 'Clinician',
    allowedRoles: ['ROLE_CLINICIAN_RMP', 'ROLE_CARE_COORDINATOR'],
    description: '30-Second Glanceable Canvas & Trajectory Timeline',
  },
  {
    id: 'PG-MRG-01',
    path: '/:tenantSlug/duplicates',
    title: 'Duplicate Resolution',
    section: 'Clinician',
    allowedRoles: ['ROLE_CLINICIAN_RMP', 'ROLE_CLINIC_ADMIN'],
    description: 'Duplicate Candidate Match & Merge Resolution Queue',
  },

  // Ingestion & Quarantine Operations
  {
    id: 'PG-ING-01',
    path: '/:tenantSlug/ingestion',
    title: 'Data Ingestion Hub',
    section: 'Ingestion',
    allowedRoles: ['ROLE_CARE_COORDINATOR', 'ROLE_CLINIC_ADMIN'],
    description: 'Batch File Ingestion, Idempotency Checks & Quarantine Manager',
  },

  // Clinic Administration & Governance
  {
    id: 'PG-ADM-01',
    path: '/:tenantSlug/admin/clinic',
    title: 'Clinic Settings',
    section: 'Admin',
    allowedRoles: ['ROLE_CLINIC_ADMIN'],
    description: 'Clinic Profile, Operating Parameters & Ranges',
  },
  {
    id: 'PG-AUD-01',
    path: '/:tenantSlug/admin/audit-log',
    title: 'Audit Ledger',
    section: 'Admin',
    allowedRoles: ['ROLE_CLINIC_ADMIN'],
    description: 'Immutable Cryptographic Audit Trail Explorer',
  },
  {
    id: 'PG-DPDP-01',
    path: '/:tenantSlug/admin/privacy-requests',
    title: 'DPDP Privacy Manager',
    section: 'Admin',
    allowedRoles: ['ROLE_CLINIC_ADMIN'],
    description: 'DPDP Data Subject Rights Manager & 72h SLA SLA Tracker',
  },
];
