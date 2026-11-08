import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { AbdmFhirConsole } from '../components/interop/AbdmFhirConsole';
import { apiClient } from '../api/client';
import type {
  AbdmStatusResponse,
  AbhaVerificationResponse,
  FhirBundle,
  FhirValidationResponse,
  HipDiscoveryResponse,
} from '../api/types';

const MOCK_ABDM_STATUS: AbdmStatusResponse = {
  implementation_guide: 'NRCeS NDHM FHIR R4 Implementation Guide v0.1.0',
  conformance_status: 'MAPPING_AND_CONFORMANCE_READY',
  is_official_nha_certified: false,
  statutory_gate_notice:
    'STATUTORY ACCEPTANCE GATE: Mappings and conformance tests verified against NRCeS schemas. Official ABDM Stage 1-3 certification requires formal NHA Sandbox Bridge testing and clinical partner MOU. Never claim ABDM certification from a mapping-only test.',
  supported_milestones: [
    'M1: ABHA Creation, Verification & Linking',
    'M2: Health Information Provider (HIP) Discovery & Data Transfer',
    'M3: Health Information User (HIU) Consent & Health Data Exchange',
  ],
  sovereign_hosting_region:
    'Cloudflare Edge (India PoPs) & Zoho Cloud (Chennai/Mumbai Sovereign Data Centers)',
  disclaimer:
    'Non-Device Clinical Decision Support. All historical values trace to certified laboratory artifacts.',
};

const MOCK_ABHA_RESPONSE: AbhaVerificationResponse = {
  abha_id: '91-1234-5678-9012',
  is_valid_format: true,
  verification_status: 'ACTIVE_VERIFIED',
  abha_number: '91-1234-5678-9012',
  abha_address: 'patient.verified@abdm',
  kyc_status: 'AADHAAR_KYC_VERIFIED',
  auth_methods: ['MOBILE_OTP', 'AADHAAR_OTP'],
  message: 'ABHA identifier verified active in NHA Sandbox simulation.',
};

const MOCK_HIP_RESPONSE: HipDiscoveryResponse = {
  matched: true,
  patient_reference: 'pat-001',
  display_name: 'Rajeshwar Prasad',
  care_contexts: [
    {
      care_context_reference: 'CC-T2DM-UHID-DEL-8801',
      display: 'Outpatient Diabetes Longitudinal Follow-up (Dr. Rajiv Malhotra)',
    },
  ],
  message: 'Patient matched successfully in Health Information Provider (HIP) registry.',
};

const MOCK_BUNDLE: FhirBundle = {
  resourceType: 'Bundle',
  id: 'bundle-demo-001',
  meta: {
    versionId: '1',
    lastUpdated: '2026-11-08T09:30:00Z',
    profile: ['https://nrces.in/ndhm/fhir/r4/StructureDefinition/DocumentBundle'],
  },
  identifier: {
    system: 'https://minddm.in/fhir/bundle',
    value: 'bundle-demo-001',
  },
  type: 'document',
  timestamp: '2026-11-08T09:30:00Z',
  total: 4,
  entry: [
    {
      fullUrl: 'urn:uuid:pat-001',
      resource: {
        resourceType: 'Patient',
        id: 'pat-001',
      },
    },
    {
      fullUrl: 'urn:uuid:obs-001',
      resource: {
        resourceType: 'Observation',
        id: 'obs-001',
      },
    },
    {
      fullUrl: 'urn:uuid:med-001',
      resource: {
        resourceType: 'MedicationStatement',
        id: 'med-001',
      },
    },
    {
      fullUrl: 'urn:uuid:prov-001',
      resource: {
        resourceType: 'Provenance',
        id: 'prov-001',
      },
    },
  ],
};

const MOCK_VALIDATION_SUCCESS: FhirValidationResponse = {
  is_valid: true,
  profile_checked: 'https://nrces.in/ndhm/fhir/r4/StructureDefinition/Bundle',
  issues_detected: [],
  message: 'Resource conforms to NRCeS FHIR R4 profile.',
};

describe('AbdmFhirConsole Component (V2-P44)', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.spyOn(apiClient, 'getAbdmStatus').mockResolvedValue(MOCK_ABDM_STATUS);
    vi.spyOn(apiClient, 'verifyAbha').mockResolvedValue(MOCK_ABHA_RESPONSE);
    vi.spyOn(apiClient, 'discoverHipPatient').mockResolvedValue(MOCK_HIP_RESPONSE);
    vi.spyOn(apiClient, 'exportPatientFhirBundle').mockResolvedValue(MOCK_BUNDLE);
    vi.spyOn(apiClient, 'validateFhirResource').mockResolvedValue(MOCK_VALIDATION_SUCCESS);
  });

  it('renders ABDM milestone readiness status and statutory non-certification gate notice', async () => {
    render(<AbdmFhirConsole />);

    await waitFor(() => {
      expect(screen.getByText(/NRCeS FHIR R4 & ABDM Interoperability/i)).toBeInTheDocument();
    });

    // Verify statutory disclaimer and non-certification assertion
    expect(screen.getByText(/Statutory Acceptance Gate \(INV-ABDM-CERT\): Non-Certification Assertion/i)).toBeInTheDocument();
    expect(screen.getByText(/Never claim ABDM certification from a mapping-only test/i)).toBeInTheDocument();
    expect(screen.getByText(/NO \(Mapping & Conformance Ready\)/i)).toBeInTheDocument();
    expect(screen.getByText(/Zoho Cloud \(Chennai & Mumbai Data Centers\)/i)).toBeInTheDocument();
  });

  it('renders the 3 ABDM milestones cards (M1, M2, M3)', async () => {
    render(<AbdmFhirConsole />);

    await waitFor(() => {
      expect(screen.getByText(/M1: ABHA Authentication/i)).toBeInTheDocument();
      expect(screen.getByText(/M2: HIP Data Transfer/i)).toBeInTheDocument();
      expect(screen.getByText(/M3: HIU Data Exchange/i)).toBeInTheDocument();
    });
  });

  it('exports NRCeS FHIR Document Bundle and validates profile conformance', async () => {
    render(<AbdmFhirConsole />);

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Export & Validate/i })).toBeInTheDocument();
    });

    const exportBtn = screen.getByRole('button', { name: /Export & Validate/i });
    fireEvent.click(exportBtn);

    await waitFor(() => {
      expect(apiClient.exportPatientFhirBundle).toHaveBeenCalledWith('pat-001');
      expect(apiClient.validateFhirResource).toHaveBeenCalled();
      expect(screen.getByText(/Conformance Passed/i)).toBeInTheDocument();
      expect(screen.getByText(/NRCeS Document Bundle \(4 Entries\)/i)).toBeInTheDocument();
    });
  });

  it('simulates ABHA verification (Milestone 1)', async () => {
    render(<AbdmFhirConsole />);

    await waitFor(() => {
      expect(screen.getByText(/ABHA Verification \(M1\)/i)).toBeInTheDocument();
    });

    const m1Tab = screen.getByText(/ABHA Verification \(M1\)/i);
    fireEvent.click(m1Tab);

    const verifyBtn = screen.getByRole('button', { name: /Verify ABHA/i });
    fireEvent.click(verifyBtn);

    await waitFor(() => {
      expect(apiClient.verifyAbha).toHaveBeenCalledWith({ abha_id: '91-1234-5678-9012' });
      expect(screen.getByText('ACTIVE_VERIFIED')).toBeInTheDocument();
      expect(screen.getByText('AADHAAR_KYC_VERIFIED')).toBeInTheDocument();
      expect(screen.getByText('patient.verified@abdm')).toBeInTheDocument();
    });
  });

  it('simulates Health Information Provider (HIP) patient discovery (Milestone 2)', async () => {
    render(<AbdmFhirConsole />);

    await waitFor(() => {
      expect(screen.getByText(/HIP Discovery \(M2\)/i)).toBeInTheDocument();
    });

    const m2Tab = screen.getByText(/HIP Discovery \(M2\)/i);
    fireEvent.click(m2Tab);

    const discoverBtn = screen.getByRole('button', { name: /Discover in HIP/i });
    fireEvent.click(discoverBtn);

    await waitFor(() => {
      expect(apiClient.discoverHipPatient).toHaveBeenCalledWith({
        patient_phone: '+919876543210',
        gender: 'M',
        year_of_birth: 1968,
      });
      expect(screen.getByText('MATCHED')).toBeInTheDocument();
      expect(screen.getByText('Rajeshwar Prasad')).toBeInTheDocument();
      expect(screen.getByText(/Outpatient Diabetes Longitudinal Follow-up/i)).toBeInTheDocument();
    });
  });

  it('displays the authoritative LOINC and RxNorm terminology matrix', async () => {
    render(<AbdmFhirConsole />);

    await waitFor(() => {
      expect(screen.getByText(/Terminology Matrix/i)).toBeInTheDocument();
    });

    const termTab = screen.getByText(/Terminology Matrix/i);
    fireEvent.click(termTab);

    expect(screen.getByText(/4548-4/i)).toBeInTheDocument();
    expect(screen.getByText(/Hemoglobin A1c \(HbA1c\)/i)).toBeInTheDocument();
    expect(screen.getByText(/1558-6/i)).toBeInTheDocument();
    expect(screen.getByText(/Metformin/i)).toBeInTheDocument();
    expect(screen.getByText(/6809/i)).toBeInTheDocument();
    expect(screen.getAllByText(/is_inferred_ingestion = false/i).length).toBeGreaterThanOrEqual(1);
  });
});
