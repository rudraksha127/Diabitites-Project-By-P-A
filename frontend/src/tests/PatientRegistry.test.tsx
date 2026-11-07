import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { PatientDirectory } from '../components/patient/PatientDirectory';
import { DuplicateReviewModal } from '../components/patient/DuplicateReviewModal';
import { LongitudinalTimelineView } from '../components/patient/LongitudinalTimelineView';
import type { DuplicateCandidate, Patient, PatientTimeline } from '../api/types';

const mockPatients: Patient[] = [
  {
    id: 'pat-001',
    tenant_id: 'org-test',
    full_name: 'Anil Kumar',
    uhid: 'UHID-2024-001',
    primary_diabetologist: 'Dr. Sharma',
    year_of_birth: 1970,
    biological_sex: 'M',
    phone_masked: '+91 98111*** **123',
    status: 'ACTIVE',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  },
];

const mockCandidates: DuplicateCandidate[] = [
  {
    candidate_id: 'dup-001',
    tenant_id: 'org-test',
    patient_a: mockPatients[0],
    patient_b: {
      ...mockPatients[0],
      id: 'pat-002',
      full_name: 'Anil K. Verma',
      uhid: 'UHID-2024-002',
    },
    match_type: 'DETERMINISTIC_PHONE_YOB',
    confidence_score: 0.98,
    status: 'PENDING_REVIEW',
    detected_at: '2026-09-01T12:00:00Z',
  },
];

const mockTimeline: PatientTimeline = {
  patient_id: 'pat-001',
  uhid: 'UHID-2024-001',
  full_name: 'Anil Kumar',
  total_events: 1,
  is_diagnostic_device: false,
  disclaimer: 'Non-Device Clinical Decision Support.',
  events: [
    {
      event_id: 'obs-001',
      patient_id: 'pat-001',
      event_type: 'LAB_OBSERVATION',
      observation_code: '4548-4',
      observation_name: 'Hemoglobin A1c (HbA1c)',
      raw_value: '8.8',
      raw_unit: '%',
      canonical_value: 8.8,
      canonical_unit: '%',
      source_system: 'LIMS-DrLalPath',
      source_lab_name: 'Dr. Lal PathLabs National Reference Lab',
      source_artifact_sha256: '4b6c38210f9e917d05779c1e1bc2a94567ef091a1420b923101c59bb7e934a12',
      effective_time: '2026-10-10T08:15:00Z',
      recorded_time: '2026-10-10T14:20:00Z',
      received_time: '2026-10-10T16:05:00Z',
      available_time: '2026-10-10T16:10:00Z',
      days_since_observation: 28,
      freshness_status: 'CURRENT',
      is_out_of_bounds: false,
    },
  ],
};

describe('V2-P38 Patient Registry & Longitudinal Timeline Components', () => {
  it('renders patient directory with search input and masked phone numbers', () => {
    const handleSelect = vi.fn();
    render(
      <PatientDirectory
        patients={mockPatients}
        onSelectPatient={handleSelect}
        pendingDuplicateCount={1}
      />
    );

    expect(screen.getByText('Outpatient Patient Registry')).toBeInTheDocument();
    expect(screen.getByTestId('patient-search-input')).toBeInTheDocument();
    expect(screen.getByText('UHID-2024-001')).toBeInTheDocument();
    expect(screen.getByText('Anil Kumar')).toBeInTheDocument();
    expect(screen.getByText('+91 98111*** **123')).toBeInTheDocument();
  });

  it('renders duplicate candidate modal and requires human confirmation with justification', async () => {
    const handleMerge = vi.fn().mockResolvedValue(undefined);
    const handleClose = vi.fn();

    render(
      <DuplicateReviewModal
        candidates={mockCandidates}
        onClose={handleClose}
        onConfirmMerge={handleMerge}
      />
    );

    expect(screen.getByTestId('duplicate-review-modal')).toBeInTheDocument();
    expect(screen.getByText(/Human Confirmation Required/i)).toBeInTheDocument();
    expect(screen.getByText(/DETERMINISTIC_PHONE_YOB/i)).toBeInTheDocument();
    expect(screen.getByText('98%')).toBeInTheDocument();

    const mergeBtn = screen.getByTestId('confirm-merge-btn');
    expect(mergeBtn).toBeInTheDocument();

    // Trigger merge without reason -> should show validation error
    fireEvent.click(mergeBtn);
    expect(screen.getByText(/Please provide a clinical justification/i)).toBeInTheDocument();
    expect(handleMerge).not.toHaveBeenCalled();

    // Provide valid reason and submit
    const reasonInput = screen.getByTestId('merge-reason-input');
    fireEvent.change(reasonInput, {
      target: { value: 'Verified matching Aadhaar card at desk' },
    });
    fireEvent.click(mergeBtn);

    expect(handleMerge).toHaveBeenCalledWith(
      'pat-002',
      'pat-001',
      'Verified matching Aadhaar card at desk'
    );
  });

  it('renders longitudinal timeline with certified laboratory provenance and 4-tier timestamps', () => {
    const handleBack = vi.fn();
    render(<LongitudinalTimelineView timeline={mockTimeline} onBack={handleBack} />);

    expect(screen.getByTestId('longitudinal-timeline-view')).toBeInTheDocument();
    expect(screen.getByTestId('timeline-cds-watermark')).toHaveTextContent(
      /Statutory Non-Device Clinical Decision Support/i
    );

    expect(screen.getByText('Hemoglobin A1c (HbA1c)')).toBeInTheDocument();
    expect(screen.getByText('LOINC 4548-4')).toBeInTheDocument();
    expect(screen.getByText('8.8')).toBeInTheDocument();
    expect(screen.getByText(/Dr. Lal PathLabs National Reference Lab/i)).toBeInTheDocument();
    expect(screen.getByText(/LIMS-DrLalPath/i)).toBeInTheDocument();

    // 4-Tier Decoupled Timestamps
    expect(screen.getByText('2026-10-10T08:15:00Z')).toBeInTheDocument();
    expect(screen.getByText('2026-10-10T14:20:00Z')).toBeInTheDocument();
    expect(screen.getByText('2026-10-10T16:05:00Z')).toBeInTheDocument();
    expect(screen.getByText('2026-10-10T16:10:00Z')).toBeInTheDocument();

    // Freshness status
    expect(screen.getByText(/CURRENT \(28d ago\)/i)).toBeInTheDocument();
  });
});
