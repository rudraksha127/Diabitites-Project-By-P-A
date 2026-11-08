import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { PatientPortalView } from '../components/portal/PatientPortalView';
import { apiClient } from '../api/client';
import type {
  PatientPortalOverviewResponse,
  PatientVitalsReadingResponse,
  PatientAdherenceLogResponse,
  DpdpConsentPreferences,
} from '../api/types';

const MOCK_OVERVIEW: PatientPortalOverviewResponse = {
  patient_id: 'pat-portal-01',
  tenant_id: 'TENANT_APOLLO',
  full_name: 'Vikramjit Sen',
  uhid: 'UHID-DEL-9921',
  age: 52,
  gender: 'M',
  primary_diabetologist: 'Dr. R. K. Sharma, MD',
  recent_readings: [
    {
      reading_id: 'read_001',
      patient_id: 'pat-portal-01',
      tenant_id: 'TENANT_APOLLO',
      recorded_time: '2026-11-08T07:30:00Z',
      created_at: '2026-11-08T07:30:00Z',
      glucose_mg_dl: 128.0,
      meal_context: 'FASTING',
      systolic_bp: 124,
      diastolic_bp: 80,
      pulse_bpm: 72,
      weight_kg: 76.5,
      symptoms: 'Normal morning reading',
      source: 'PATIENT_REPORTED',
      is_certified_lab: false,
      review_status: 'PENDING_CLINICAL_REVIEW',
      statutory_notice: 'Self-reported observation for informational tracking.',
    },
  ],
  active_prescriptions: [
    {
      medication_name: 'Metformin 500mg',
      dosage: '500 mg',
      frequency: 'BID (Twice Daily)',
      route: 'ORAL',
      prescribed_by: 'Dr. R. K. Sharma',
      instructions: 'Take immediately after food',
      is_active: true,
    },
  ],
  recent_adherence_logs: [],
  recent_documents: [],
  consent_preferences: {
    purpose_a_direct_care: true,
    purpose_b_testing_reminders: true,
    purpose_c_research_anonymized: false,
    caregiver_access_permitted: false,
    last_updated_at: '2026-11-01T10:00:00Z',
    notice: 'Consent may be withdrawn or modified at any time under DPDP Act 2023 Section 6.',
  },
  upcoming_followup: 'Quarterly In-Person Review in 6 weeks',
  statutory_disclaimer:
    'MIND-DM Patient Portal is an informational companion for personal tracking and communication with your doctor. It does NOT provide diagnosis, emergency triaging, or treatment changes.',
};

describe('V2-P42 Patient Contribution PWA & Data Governance', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.spyOn(apiClient, 'getPortalOverview').mockResolvedValue(MOCK_OVERVIEW);
  });

  it('renders patient portal PWA view with patient identity and navigation tabs', async () => {
    render(<PatientPortalView patientId="pat-portal-01" />);

    expect(screen.getByTestId('patient-portal-loading')).toBeDefined();

    await waitFor(() => {
      expect(screen.getByTestId('patient-portal-view')).toBeDefined();
    });

    expect(screen.getByTestId('portal-patient-name').textContent).toContain('Vikramjit Sen');
    expect(screen.getByTestId('portal-tab-readings')).toBeDefined();
    expect(screen.getByTestId('portal-tab-adherence')).toBeDefined();
    expect(screen.getByTestId('portal-tab-reports')).toBeDefined();
    expect(screen.getByTestId('portal-tab-consent')).toBeDefined();
    expect(screen.getByTestId('portal-tab-history')).toBeDefined();
    expect(screen.getByTestId('statutory-disclaimer-watermark')).toBeDefined();
  });

  it('logs self-reported capillary glucose and updates readings list with PATIENT REPORTED badge', async () => {
    const mockCreatedReading: PatientVitalsReadingResponse = {
      reading_id: 'read_new_02',
      patient_id: 'pat-portal-01',
      tenant_id: 'TENANT_APOLLO',
      recorded_time: new Date().toISOString(),
      created_at: new Date().toISOString(),
      glucose_mg_dl: 142.5,
      meal_context: 'FASTING',
      systolic_bp: 125,
      diastolic_bp: 82,
      pulse_bpm: 76,
      weight_kg: 76.0,
      symptoms: 'Feeling energetic after morning walk',
      source: 'PATIENT_REPORTED',
      is_certified_lab: false,
      review_status: 'PENDING_CLINICAL_REVIEW',
      statutory_notice: 'Self-reported observation for informational tracking.',
    };

    const recordSpy = vi.spyOn(apiClient, 'recordPortalVitals').mockResolvedValue(mockCreatedReading);

    render(<PatientPortalView patientId="pat-portal-01" />);

    await waitFor(() => {
      expect(screen.getByTestId('patient-vitals-logging-card')).toBeDefined();
    });

    // Enter glucose value
    const glucoseInput = screen.getByTestId('portal-glucose-input');
    fireEvent.change(glucoseInput, { target: { value: '142.5' } });

    // Enter systolic & diastolic
    fireEvent.change(screen.getByTestId('portal-systolic-input'), { target: { value: '125' } });
    fireEvent.change(screen.getByTestId('portal-diastolic-input'), { target: { value: '82' } });

    // Submit form
    const submitBtn = screen.getByTestId('portal-submit-vitals-btn');
    fireEvent.click(submitBtn);

    await waitFor(() => {
      expect(recordSpy).toHaveBeenCalledTimes(1);
    });

    expect(recordSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        patient_id: 'pat-portal-01',
        glucose_mg_dl: 142.5,
        meal_context: 'FASTING',
        systolic_bp: 125,
        diastolic_bp: 82,
      })
    );

    expect(screen.getByTestId('vitals-logging-success-banner')).toBeDefined();
    expect(screen.getByTestId('patient-reported-badge').textContent).toContain('PATIENT REPORTED');
  });

  it('enforces non-causal language validation on symptoms entry', async () => {
    render(<PatientPortalView patientId="pat-portal-01" />);

    await waitFor(() => {
      expect(screen.getByTestId('portal-symptoms-input')).toBeDefined();
    });

    const symptomsInput = screen.getByTestId('portal-symptoms-input');
    // Enter causal text: "caused"
    fireEvent.change(symptomsInput, {
      target: { value: 'High sugar caused headache and tiredness' },
    });

    // Verify warning message is visible and submit button is disabled
    expect(screen.getByText(/Avoid causal phrasing/)).toBeDefined();
    const submitBtn = screen.getByTestId('portal-submit-vitals-btn') as HTMLButtonElement;
    expect(submitBtn.disabled).toBe(true);

    // Fix wording to neutral observation
    fireEvent.change(symptomsInput, {
      target: { value: 'Headache and tiredness observed' },
    });
    expect(submitBtn.disabled).toBe(false);
  });

  it('submits medication adherence log and enforces Tier 4 evidence badge', async () => {
    const mockAdherence: PatientAdherenceLogResponse = {
      log_id: 'adh_new_01',
      patient_id: 'pat-portal-01',
      tenant_id: 'TENANT_APOLLO',
      medication_name: 'Metformin 500mg',
      scheduled_time: new Date().toISOString(),
      actual_taken_time: new Date().toISOString(),
      adherence_status: 'TAKEN_AS_PRESCRIBED',
      dose_taken_mg: 500.0,
      evidence_tier: '4_SELF_REPORT',
      is_inferred_ingestion: false,
      created_at: new Date().toISOString(),
    };

    const adherenceSpy = vi.spyOn(apiClient, 'recordPortalAdherence').mockResolvedValue(mockAdherence);

    render(<PatientPortalView patientId="pat-portal-01" />);

    await waitFor(() => {
      expect(screen.getByTestId('portal-tab-adherence')).toBeDefined();
    });

    // Switch to adherence tab
    fireEvent.click(screen.getByTestId('portal-tab-adherence'));

    await waitFor(() => {
      expect(screen.getByTestId('patient-adherence-card')).toBeDefined();
    });

    expect(screen.getByTestId('adherence-tier-badge').textContent).toContain('TIER 4 (SELF-REPORT)');
    expect(screen.getByTestId('adherence-selected-med-display')).toBeDefined();

    // Submit adherence log
    const submitBtn = screen.getByTestId('portal-submit-adherence-btn');
    fireEvent.click(submitBtn);

    await waitFor(() => {
      expect(adherenceSpy).toHaveBeenCalledTimes(1);
    });

    expect(adherenceSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        patient_id: 'pat-portal-01',
        medication_name: 'Metformin 500mg',
        adherence_status: 'TAKEN_AS_PRESCRIBED',
      })
    );
  });

  it('manages DPDP Act 2023 consent preferences with withdrawable toggles', async () => {
    const mockUpdatedConsent: DpdpConsentPreferences = {
      purpose_a_direct_care: true,
      purpose_b_testing_reminders: true,
      purpose_c_research_anonymized: true,
      caregiver_access_permitted: true,
      caregiver_name: 'Anita Sen',
      caregiver_phone_masked: '+91 98112 ****88',
      last_updated_at: new Date().toISOString(),
      notice: 'Consent may be withdrawn or modified at any time under DPDP Act 2023 Section 6.',
    };

    const consentSpy = vi.spyOn(apiClient, 'updatePortalConsent').mockResolvedValue(mockUpdatedConsent);

    render(<PatientPortalView patientId="pat-portal-01" />);

    await waitFor(() => {
      expect(screen.getByTestId('portal-tab-consent')).toBeDefined();
    });

    // Switch to consent tab
    fireEvent.click(screen.getByTestId('portal-tab-consent'));

    await waitFor(() => {
      expect(screen.getByTestId('patient-consent-card')).toBeDefined();
    });

    expect(screen.getByTestId('dpdp-compliance-badge').textContent).toContain('DPDP ACT 2023');

    // Toggle Purpose C
    const purposeCCheck = screen.getByTestId('portal-consent-purpose-c') as HTMLInputElement;
    fireEvent.click(purposeCCheck);

    // Save preferences
    const submitBtn = screen.getByTestId('portal-submit-consent-btn');
    fireEvent.click(submitBtn);

    await waitFor(() => {
      expect(consentSpy).toHaveBeenCalledTimes(1);
    });

    expect(consentSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        purpose_b_testing_reminders: true,
        purpose_c_research_anonymized: true,
      }),
      'pat-portal-01'
    );
  });
});
