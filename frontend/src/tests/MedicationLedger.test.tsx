import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MedicationLedgerView } from '../components/medication/MedicationLedgerView';
import { MedicationImportWizard } from '../components/medication/MedicationImportWizard';
import type { PatientMedicationLedger, ImportPreview } from '../api/types';
import { apiClient } from '../api/client';

const mockLedger: PatientMedicationLedger = {
  patient_id: 'PAT-TEST-001',
  tenant_id: 'org-test',
  total_events: 3,
  active_regimens_count: 2,
  is_diagnostic: false,
  statutory_disclaimer: 'Non-Device Clinical Decision Support.',
  events: [
    {
      event_id: 'med-001',
      patient_id: 'PAT-TEST-001',
      tenant_id: 'org-test',
      medication_name: 'Metformin',
      brand_name: 'Glycomet',
      rxnorm_cui: '6809',
      atc_code: 'A10BA02',
      drug_class: 'Biguanide',
      event_type: 'PRESCRIPTION_ORDER',
      evidence_tier: '1_PRESCRIPTION',
      timestamps: {
        effective_time: '2026-10-15T09:30:00Z',
        recorded_time: '2026-10-15T09:30:00Z',
        received_time: '2026-10-15T09:31:00Z',
        available_time: '2026-10-15T09:31:00Z',
      },
      dose: 500,
      dose_unit: 'mg',
      frequency: 'BID',
      route: 'ORAL',
      source_system: 'Apollo-EHR',
      prescriber_name: 'Dr. Rajesh Sharma, MD',
      is_active: true,
      is_inferred_ingestion: false,
      confidence_score: 1.0,
      provenance_hash: '9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b',
      idempotency_key: 'idemp-metformin-001',
      created_at: '2026-10-15T09:31:00Z',
      is_diagnostic: false,
    },
    {
      event_id: 'med-002',
      patient_id: 'PAT-TEST-001',
      tenant_id: 'org-test',
      medication_name: 'Empagliflozin',
      brand_name: 'Jardiance',
      rxnorm_cui: '1545653',
      event_type: 'REGIMEN_START',
      evidence_tier: '1_PRESCRIPTION',
      timestamps: {
        effective_time: '2026-10-15T09:30:00Z',
        recorded_time: '2026-10-15T09:30:00Z',
        received_time: '2026-10-15T09:31:00Z',
        available_time: '2026-10-15T09:31:00Z',
      },
      dose: 10,
      dose_unit: 'mg',
      frequency: 'QD',
      route: 'ORAL',
      source_system: 'Apollo-EHR',
      is_active: true,
      is_inferred_ingestion: false,
      confidence_score: 1.0,
      provenance_hash: '8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9a',
      idempotency_key: 'idemp-empagliflozin-001',
      created_at: '2026-10-15T09:31:00Z',
      is_diagnostic: false,
    },
    {
      event_id: 'med-003',
      patient_id: 'PAT-TEST-001',
      tenant_id: 'org-test',
      medication_name: 'Glimepiride',
      brand_name: 'Amaryl',
      rxnorm_cui: '25789',
      event_type: 'DISCONTINUATION',
      evidence_tier: '1_PRESCRIPTION',
      timestamps: {
        effective_time: '2026-10-15T09:30:00Z',
        recorded_time: '2026-10-15T09:30:00Z',
        received_time: '2026-10-15T09:31:00Z',
        available_time: '2026-10-15T09:31:00Z',
      },
      dose: 2,
      dose_unit: 'mg',
      frequency: 'QD',
      route: 'ORAL',
      source_system: 'Apollo-EHR',
      is_active: false,
      is_inferred_ingestion: false,
      confidence_score: 1.0,
      provenance_hash: '7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9a8b',
      idempotency_key: 'idemp-glimepiride-stop-001',
      created_at: '2026-10-15T09:31:00Z',
      is_diagnostic: false,
    },
  ],
};

describe('V2-P39 Medication Ledger & Import Wizard Components', () => {
  it('renders Medication Ledger with evidence taxonomy, drug details, and statutory watermark', () => {
    render(<MedicationLedgerView ledger={mockLedger} />);

    // Table elements
    expect(screen.getByText('Patient Medication Ledger')).toBeDefined();
    expect(screen.getByText('Metformin')).toBeDefined();
    expect(screen.getByText('(Glycomet)')).toBeDefined();
    expect(screen.getByText('Empagliflozin')).toBeDefined();
    expect(screen.getByText('Glimepiride')).toBeDefined();

    // Taxonomy Badges
    expect(screen.getByText('Rx Order')).toBeDefined();
    expect(screen.getByText('Regimen Start')).toBeDefined();
    expect(screen.getByText('Discontinued')).toBeDefined();

    // Invariant assertion banner
    expect(
      screen.getByText(/never infers or derives physiological drug ingestion/i)
    ).toBeDefined();
  });

  it('filters active regimens when toggle button is clicked', () => {
    render(<MedicationLedgerView ledger={mockLedger} />);

    // Initially all 3 rows present
    expect(screen.getByText('Glimepiride')).toBeDefined();

    // Click filter to show active only
    const filterBtn = screen.getByText('Show All Events');
    fireEvent.click(filterBtn);

    // Active button state updated
    expect(screen.getByText('Showing Active Only')).toBeDefined();
    // Inactive Glimepiride should be filtered out
    expect(screen.queryByText('Glimepiride')).toBeNull();
    // Active ones should remain
    expect(screen.getByText('Metformin')).toBeDefined();
    expect(screen.getByText('Empagliflozin')).toBeDefined();
  });

  it('renders Medication Import Wizard and progresses from upload to mapping and preview', async () => {
    const mockPreviewResponse: ImportPreview = {
      filename: 'sample.csv',
      file_hash_sha256: 'abc123hash',
      detected_columns: ['patient_id', 'medication_name', 'event_type', 'effective_date', 'dose'],
      suggested_mapping: {
        patient_id_column: 'patient_id',
        medication_name_column: 'medication_name',
        event_type_column: 'event_type',
        effective_date_column: 'effective_date',
        dose_column: 'dose',
      },
      total_rows_detected: 2,
      valid_rows_count: 2,
      duplicate_rows_count: 0,
      quarantine_rows_count: 0,
      sample_valid_rows: [
        {
          patient_id: 'PAT-001',
          medication_name: 'Metformin',
          event_type: 'PRESCRIPTION_ORDER',
          effective_time: '2026-01-15T09:30:00Z',
          dose: 500,
        },
      ],
      sample_quarantine_rows: [],
      is_diagnostic: false,
    };

    vi.spyOn(apiClient, 'previewMedicationImport').mockResolvedValue(mockPreviewResponse);

    const handleClose = vi.fn();
    render(<MedicationImportWizard onClose={handleClose} />);

    // Step 1: Input CSV
    expect(screen.getByText('Controlled Medication Batch Import Wizard')).toBeDefined();
    expect(screen.getByText('1. Select & Input CSV')).toBeDefined();

    // Load sample template button
    const sampleBtn = screen.getByText('Load Sample CSV');
    fireEvent.click(sampleBtn);

    // Click Preview & Map button
    const previewBtn = screen.getByText('Preview & Map');
    fireEvent.click(previewBtn);

    // Step 2: Field Mapping appears
    await waitFor(() => {
      expect(screen.getByText('2. Field Mapping')).toBeDefined();
      expect(screen.getByText(/Detected/i)).toBeDefined();
    });

    // Confirm Mapping
    const confirmBtn = screen.getByText('Confirm Mapping');
    fireEvent.click(confirmBtn);

    // Step 3: Validation Preview appears
    await waitFor(() => {
      expect(screen.getByText('3. Validation Preview')).toBeDefined();
      expect(screen.getByText('Total Detected')).toBeDefined();
      expect(screen.getByText('Valid Ready')).toBeDefined();
    });
  });
});
