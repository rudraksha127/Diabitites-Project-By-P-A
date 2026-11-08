import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { ClinicalReviewDispositionModal } from '../components/dashboard/ClinicalReviewDispositionModal';
import { apiClient } from '../api/client';
import type { ClinicalReviewResponse, PreVisitSummary } from '../api/types';

const MOCK_SUMMARY: PreVisitSummary = {
  patient_id: 'pat-402',
  tenant_id: 'org-apollo-delhi',
  uhid: 'DEL-2024-8101',
  full_name: 'Rajesh Kumar',
  age: 54,
  biological_sex: 'M',
  phone_masked: '+91 98*** **410',
  abha_id: 'rajesh.kumar@abdm',
  primary_diabetologist: 'Dr. Rajesh Sharma, MD',
  generated_at: '2026-11-08T08:00:00Z',
  trajectory_glance: {
    latest_hba1c: 8.4,
    baseline_hba1c: 7.2,
    hba1c_delta: 1.2,
    latest_hba1c_date: '2026-10-10',
    latest_egfr: 64,
    latest_egfr_date: '2026-10-10',
    egfr_slope_24m: -2.1,
    latest_bp: '138/84',
    mean_sbp_90d: 136,
    adherence_pdc_180d: 0.64,
    adherence_gap_detected: true,
    freshness_category: 'FRESH_UNDER_90D',
  },
  cds_disposition: {
    delivery_status: 'DELIVERED',
    clinical_tier: 'RED',
    calibrated_risk_score: 0.84,
    conformal_prediction_set: [1],
    conformal_confidence_level: 0.9,
    coverage_guarantee: '90% Conformal Coverage',
    is_sufficient: true,
    abstention_reasons: [],
    approved_reasons: [
      'Elevated HbA1c trajectory (8.4%) statistically associated with higher risk of prospective glycemic drift.',
    ],
    actionable_checklist: ['Review oral regimen intensification', 'Audit medication refill gaps'],
    is_diagnostic: false,
    statutory_watermark:
      'Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device.',
  },
  active_regimens: [],
  recent_labs: [],
  has_quarantine_records: false,
  regulatory_classification: 'Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)',
  is_diagnostic: false,
  statutory_disclaimer:
    'Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device under US FDA 520(o) and CDSCO Medical Device Rules 2017.',
};

const MOCK_REVIEW_RESPONSE: ClinicalReviewResponse = {
  is_diagnostic: false,
  statutory_disclaimer: 'CDSCO MDR 2017 Non-Device Support',
  review: {
    review_id: 'rev-test-999',
    tenant_id: 'org-apollo-delhi',
    patient_id: 'pat-402',
    status: 'COMPLETED',
    model_snapshot: {
      evaluation_id: 'eval-123',
      model_version: 'v2.0-parsimonious-champion',
      clinical_tier: 'RED',
      calibrated_risk_score: 0.84,
      conformal_prediction_set: [1],
      conformal_confidence_level: 0.9,
      data_sufficiency_status: 'SUFFICIENT',
      approved_explanation: 'Statistical drift noted',
      recommended_pathway: 'Consider SGLT2i',
      evaluated_at: '2026-11-08T08:00:00Z',
      is_diagnostic: false,
      statutory_disclaimer: 'Non-Device CDS',
    },
    human_action: {
      disposition: 'ACKNOWLEDGED',
      clinician_id: 'usr-dr-sharma-402',
      clinician_name: 'Dr. Rajesh Sharma, MD',
      clinician_registration_no: 'MCI-RMP-88392',
      clinical_rationale: undefined,
      clinical_impression_notes: 'Reviewed and agreed with care plan.',
      followup_interval: 'MONTHS_3',
      followup_actions: ['ORDER_REPEAT_HBA1C', 'MEDICATION_ADHERENCE_COUNSELING'],
      recorded_at: '2026-11-08T08:30:00Z',
      client_ip: '127.0.0.1',
    },
    provenance_hash: 'abc123def4567890abcdef1234567890abcdef1234567890abcdef1234567890',
    audit_id: 'aud-777',
    is_diagnostic: false,
    statutory_watermark: 'Non-Device CDS',
  },
};

describe('V2-P41 Clinical Review, Followup & Audit Components', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders clinical review modal with algorithmic context and physician authority', () => {
    render(
      <ClinicalReviewDispositionModal
        isOpen={true}
        onClose={vi.fn()}
        summary={MOCK_SUMMARY}
        patientId="pat-402"
      />
    );

    expect(screen.getByTestId('clinical-review-disposition-modal')).toBeDefined();
    expect(screen.getByText('Clinical Review & Consultation Disposition')).toBeDefined();
    expect(screen.getByText('RMP Authority')).toBeDefined();
    expect(screen.getByText('Rajesh Kumar (DEL-2024-8101) • Age 54 • M')).toBeDefined();

    // Algorithmic context
    expect(screen.getByTestId('modal-tier-badge')).toHaveTextContent('RED');
    expect(screen.getByText('84% Risk Estimate')).toBeDefined();
    expect(screen.getByText('90% Conformal Coverage')).toBeDefined();

    // 4 Disposition choices
    expect(screen.getByTestId('disposition-option-acknowledged')).toBeDefined();
    expect(screen.getByTestId('disposition-option-deferred')).toBeDefined();
    expect(screen.getByTestId('disposition-option-dismissed')).toBeDefined();
    expect(screen.getByTestId('disposition-option-overridden')).toBeDefined();
  });

  it('allows RMP to submit Acknowledgment with structured follow-ups and notes', async () => {
    const recordSpy = vi.spyOn(apiClient, 'recordClinicalDisposition').mockResolvedValue(MOCK_REVIEW_RESPONSE);

    render(
      <ClinicalReviewDispositionModal
        isOpen={true}
        onClose={vi.fn()}
        summary={MOCK_SUMMARY}
        patientId="pat-402"
      />
    );

    // Enter notes
    const notesInput = screen.getByTestId('clinical-notes-input');
    fireEvent.change(notesInput, {
      target: { value: 'Patient counselled on lifestyle and glycemic monitoring.' },
    });

    // Select follow-up timeframe
    const intervalSelect = screen.getByTestId('followup-interval-select');
    fireEvent.change(intervalSelect, { target: { value: 'MONTHS_3' } });

    // Submit
    const submitBtn = screen.getByTestId('submit-disposition-btn');
    fireEvent.click(submitBtn);

    await waitFor(() => {
      expect(recordSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          patient_id: 'pat-402',
          disposition: 'ACKNOWLEDGED',
          clinical_impression_notes: 'Patient counselled on lifestyle and glycemic monitoring.',
          followup_interval: 'MONTHS_3',
        })
      );
    });

    // Verify success banner and export button render
    expect(await screen.findByTestId('success-banner')).toBeDefined();
    expect(screen.getByTestId('export-report-btn')).toBeDefined();
  });

  it('enforces mandatory clinical justification on override and dismissal', async () => {
    render(
      <ClinicalReviewDispositionModal
        isOpen={true}
        onClose={vi.fn()}
        summary={MOCK_SUMMARY}
        patientId="pat-402"
      />
    );

    // Select Override
    const overrideRadio = screen.getByTestId('disposition-option-overridden');
    fireEvent.click(overrideRadio);

    // Mandatory rationale box appears
    expect(await screen.findByTestId('rationale-container')).toBeDefined();

    // Attempt to submit with empty rationale
    const submitBtn = screen.getByTestId('submit-disposition-btn');
    fireEvent.click(submitBtn);

    // Error banner appears
    expect(await screen.findByTestId('error-banner')).toHaveTextContent(
      'at least 10 characters'
    );
  });

  it('flags non-causal language in real-time if doctor enters causal terms', async () => {
    render(
      <ClinicalReviewDispositionModal
        isOpen={true}
        onClose={vi.fn()}
        summary={MOCK_SUMMARY}
        patientId="pat-402"
      />
    );

    const notesInput = screen.getByTestId('clinical-notes-input');
    fireEvent.change(notesInput, {
      target: { value: 'Acute glucose spike was caused by steroid injection.' },
    });

    // Warning banner appears
    expect(await screen.findByTestId('non-causal-warning-banner')).toBeDefined();
    expect(screen.getByText(/Language Policy Notice/)).toBeDefined();

    // Submit button is disabled
    const submitBtn = screen.getByTestId('submit-disposition-btn');
    expect(submitBtn).toBeDisabled();
  });
});
