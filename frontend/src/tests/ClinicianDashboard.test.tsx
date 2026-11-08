import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { ClinicianDashboardView } from '../components/dashboard/ClinicianDashboardView';
import { PreVisitSummaryModal } from '../components/dashboard/PreVisitSummaryModal';
import { apiClient } from '../api/client';
import type { PreVisitSummary, ReviewQueueResponse } from '../api/types';

const MOCK_QUEUE_RESPONSE: ReviewQueueResponse = {
  tenant_id: 'org-apollo-delhi',
  generated_at: '2026-11-08T08:00:00Z',
  summary: {
    total_in_queue: 3,
    high_priority_count: 1,
    elevated_coordination_count: 1,
    routine_monitoring_count: 1,
    data_deficit_count: 0,
    completed_count: 0,
  },
  items: [
    {
      queue_id: 'q-101',
      patient_id: 'pat-402',
      tenant_id: 'org-apollo-delhi',
      uhid: 'DEL-2024-8101',
      full_name: 'Rajesh Kumar',
      year_of_birth: 1972,
      age: 54,
      biological_sex: 'M',
      phone_masked: '+91 98*** **410',
      appointment_time: '10:00 AM',
      queue_status: 'IN_WAITING_ROOM',
      priority: 'HIGH_PRIORITY_REVIEW',
      clinical_tier: 'RED',
      calibrated_risk_score: 0.84,
      is_calibrated: true,
      is_diagnostic: false,
      freshness_days: 28,
      freshness_category: 'FRESH_UNDER_90D',
      data_sufficiency_status: 'SUFFICIENT',
      approved_clinical_reason:
        'Elevated HbA1c trajectory (8.4%) statistically associated with higher risk of prospective glycemic drift.',
      recommended_pathway:
        'Review oral regimen intensification (consider SGLT2i/GLP-1RA); evaluate refill gaps.',
      last_hba1c: 8.4,
      last_egfr: 64,
      last_bp: '138/84',
      active_medications_count: 2,
    },
    {
      queue_id: 'q-102',
      patient_id: 'pat-105',
      tenant_id: 'org-apollo-delhi',
      uhid: 'DEL-2024-0105',
      full_name: 'Priya Sharma',
      year_of_birth: 1980,
      age: 46,
      biological_sex: 'F',
      phone_masked: '+91 99*** **812',
      appointment_time: '10:15 AM',
      queue_status: 'CHECKED_IN',
      priority: 'ELEVATED_CARE_COORDINATION',
      clinical_tier: 'AMBER',
      calibrated_risk_score: 0.38,
      is_calibrated: true,
      is_diagnostic: false,
      freshness_days: 45,
      freshness_category: 'FRESH_UNDER_90D',
      data_sufficiency_status: 'SUFFICIENT',
      approved_clinical_reason:
        'Moderate glycemic drift (HbA1c 7.6%); refill delays identified in 5-tier dispensing log.',
      recommended_pathway:
        'Care Coordinator WhatsApp outreach to audit pharmacy refills.',
      last_hba1c: 7.6,
      last_egfr: 78,
      last_bp: '126/80',
      active_medications_count: 1,
    },
  ],
  regulatory_classification: 'Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)',
  is_diagnostic: false,
  statutory_disclaimer:
    'Informational Decision Support Only. Treat the Patient, Not the Prediction.',
};

const MOCK_PRE_VISIT_SUMMARY: PreVisitSummary = {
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
    egfr_slope_24m: -3.2,
    latest_bp: '138/84',
    mean_sbp_90d: 134,
    adherence_pdc_180d: 0.68,
    adherence_gap_detected: true,
    freshness_category: 'FRESH_UNDER_90D',
  },
  cds_disposition: {
    delivery_status: 'EVALUATED',
    clinical_tier: 'RED',
    calibrated_risk_score: 0.84,
    conformal_prediction_set: [1],
    conformal_confidence_level: 0.9,
    coverage_guarantee: '90% Empirical Coverage (Split Conformal)',
    is_sufficient: true,
    abstention_reasons: [],
    approved_reasons: [
      'Elevated HbA1c trajectory (8.4%) statistically associated with higher risk of prospective glycemic drift.',
      'Prescription refill gap detected (estimated PDC 68%).',
    ],
    actionable_checklist: [
      'Review oral antihyperglycemic regimen intensification (consider SGLT2i/GLP-1RA).',
      'Assess medication adherence barriers.',
    ],
    is_diagnostic: false,
    statutory_watermark:
      'Informational Decision Support Only. Treat the Patient, Not the Prediction.',
  },
  active_regimens: [
    {
      drug_concept_id: 'RX-6809',
      brand_or_molecule_name: 'Metformin Hydrochloride 500mg',
      dosage_and_frequency: '500 mg BD',
      evidence_tier: 'TIER_1_PRESCRIPTION',
      is_inferred_ingestion: false,
      start_date: '2026-01-15',
      days_of_supply: 90,
    },
  ],
  recent_labs: [
    {
      observation_id: 'obs-402-01',
      test_name: 'Hemoglobin A1c (HbA1c)',
      canonical_value: 8.4,
      canonical_unit: '%',
      effective_time: '2026-10-10T08:15:00Z',
      recorded_time: '2026-10-10T14:20:00Z',
      lab_facility_name: 'Dr. Lal PathLabs Rohini',
      is_abnormal: true,
    },
  ],
  has_quarantine_records: false,
  regulatory_classification: 'Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)',
  is_diagnostic: false,
  statutory_disclaimer:
    'Informational Decision Support Only. Treat the Patient, Not the Prediction.',
};

describe('V2-P40 Clinician Dashboard and Review Queue Components', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders outpatient review queue with triage cards and patient items', async () => {
    vi.spyOn(apiClient, 'getReviewQueue').mockResolvedValue(MOCK_QUEUE_RESPONSE);

    const onSelect = vi.fn();
    const onSummary = vi.fn();

    render(
      <ClinicianDashboardView
        onSelectPatient={onSelect}
        onOpenPreVisitSummary={onSummary}
      />
    );

    // Initial loading or loaded check
    await waitFor(() => {
      expect(screen.getByText('Rajesh Kumar')).toBeInTheDocument();
    });

    // Check summary metric counts
    expect(screen.getByText('Total In Queue')).toBeInTheDocument();
    expect(screen.getByText('High Priority')).toBeInTheDocument();
    expect(screen.getByText('Coordinator Care')).toBeInTheDocument();

    // Check patient items
    expect(screen.getByText(/DEL-2024-8101/i)).toBeInTheDocument();
    expect(screen.getByText(/High-Priority Review/i)).toBeInTheDocument();
    expect(screen.getByText('Priya Sharma')).toBeInTheDocument();

    // Action button triggers
    const summaryBtn = screen.getByTestId('queue-summary-btn-q-101');
    fireEvent.click(summaryBtn);
    expect(onSummary).toHaveBeenCalledWith('pat-402');

    const timelineBtn = screen.getByTestId('queue-timeline-btn-q-101');
    fireEvent.click(timelineBtn);
    expect(onSelect).toHaveBeenCalledWith('pat-402');
  });

  it('renders Pre-Visit Summary Modal with 4-card trajectory glance, CDS disposition, and 5-tier medications', () => {
    const onClose = vi.fn();
    const onTimeline = vi.fn();
    const onAcknowledge = vi.fn();

    render(
      <PreVisitSummaryModal
        isOpen={true}
        onClose={onClose}
        summary={MOCK_PRE_VISIT_SUMMARY}
        onOpenTimeline={onTimeline}
        onAcknowledge={onAcknowledge}
      />
    );

    // Header Demographics
    expect(screen.getByText('Rajesh Kumar')).toBeInTheDocument();
    expect(screen.getByText('DEL-2024-8101')).toBeInTheDocument();
    expect(screen.getByText(/ABHA: rajesh.kumar@abdm/i)).toBeInTheDocument();

    // 4-Card Glanceable Grid
    expect(screen.getByText('Latest HbA1c')).toBeInTheDocument();
    expect(screen.getByText('8.4')).toBeInTheDocument();
    expect(screen.getByText('Renal eGFR')).toBeInTheDocument();
    expect(screen.getByText('64')).toBeInTheDocument();
    expect(screen.getByText('Blood Pressure')).toBeInTheDocument();
    expect(screen.getByText('138/84')).toBeInTheDocument();
    expect(screen.getByText('68%')).toBeInTheDocument();

    // CDS Disposition Card
    const cdsCard = screen.getByTestId('cds-disposition-card');
    expect(cdsCard).toBeInTheDocument();
    expect(cdsCard).toHaveTextContent(/High-Priority Glycemic Trajectory Review Advised/i);
    expect(cdsCard).toHaveTextContent(/90% Empirical Coverage/i);
    expect(cdsCard).toHaveTextContent(/Elevated HbA1c trajectory/i);

    // Active Regimens
    expect(screen.getByText('Metformin Hydrochloride 500mg')).toBeInTheDocument();
    expect(screen.getByText(/Tier 1/i)).toBeInTheDocument();

    // Provenance Labs
    expect(screen.getByText('Dr. Lal PathLabs Rohini')).toBeInTheDocument();

    // Statutory Watermark
    expect(screen.getByText(/Non-Device CDS:/i)).toBeInTheDocument();

    // Interaction buttons
    const ackBtn = screen.getByTestId('pre-visit-acknowledge-btn');
    fireEvent.click(ackBtn);
    expect(onAcknowledge).toHaveBeenCalled();
    expect(onClose).toHaveBeenCalled();
  });

  it('renders data sufficiency abstention state cleanly without unvalidated predictions', () => {
    const abstainedSummary: PreVisitSummary = {
      ...MOCK_PRE_VISIT_SUMMARY,
      cds_disposition: {
        delivery_status: 'ABSTAINED_SPARSE_DATA',
        clinical_tier: 'ABSTAINED',
        calibrated_risk_score: null,
        conformal_prediction_set: [],
        conformal_confidence_level: 0.9,
        coverage_guarantee: 'Statutory Abstention (BR-CDS-003)',
        is_sufficient: false,
        abstention_reasons: ['insufficient_encounters'],
        approved_reasons: [
          'CDS Abstained: Only 1 recorded encounter present; minimum 2 distinct longitudinal visits required for trajectory estimation.',
        ],
        actionable_checklist: ['Schedule 3-month follow-up consultation to establish longitudinal trend baseline.'],
        is_diagnostic: false,
        statutory_watermark: 'Informational Decision Support Only.',
      },
    };

    render(
      <PreVisitSummaryModal
        isOpen={true}
        onClose={vi.fn()}
        summary={abstainedSummary}
        onOpenTimeline={vi.fn()}
      />
    );

    const cdsCard = screen.getByTestId('cds-disposition-card');
    expect(cdsCard).toHaveTextContent(/CDS Abstained — Data Sufficiency Deficit/i);
    expect(cdsCard).toHaveTextContent(/Only 1 recorded encounter present/i);
    expect(screen.queryByText(/Risk: [0-9]+/i)).not.toBeInTheDocument();
  });
});
