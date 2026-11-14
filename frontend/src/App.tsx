import { useState, useEffect, type FC } from 'react';
import { HeaderShell } from './components/ui/HeaderShell';
import { StatutoryDisclaimer } from './components/ui/StatutoryDisclaimer';
import { MetricCard } from './components/ui/Card';
import { Badge } from './components/ui/Badge';
import { Button } from './components/ui/Button';
import { PatientDirectory } from './components/patient/PatientDirectory';
import { DuplicateReviewModal } from './components/patient/DuplicateReviewModal';
import { LongitudinalTimelineView } from './components/patient/LongitudinalTimelineView';
import { MedicationLedgerView } from './components/medication/MedicationLedgerView';
import { MedicationImportWizard } from './components/medication/MedicationImportWizard';
import { ClinicianDashboardView } from './components/dashboard/ClinicianDashboardView';
import { PreVisitSummaryModal } from './components/dashboard/PreVisitSummaryModal';
import { ClinicalReviewDispositionModal } from './components/dashboard/ClinicalReviewDispositionModal';
import { PatientPortalView } from './components/portal/PatientPortalView';
import { ModelStatusDashboard } from './components/inference/ModelStatusDashboard';
import { AbdmFhirConsole } from './components/interop/AbdmFhirConsole';
import { DiaRiskDashboardView } from './components/diarisk/DiaRiskDashboardView';
import { WorkflowView } from './features/workflow/WorkflowView';
import { PatientWorkspaceLayout, type PatientSection } from './features/patients/PatientWorkspaceLayout';
import { APP_ROUTES } from './routes/routes';
import type {
  DuplicateCandidate,
  Patient,
  PatientTimeline,
  PatientMedicationLedger,
  PreVisitSummary,
} from './api/types';
import { apiClient } from './api/client';
import { Activity, Clock, Database, Users, LineChart, Pill } from 'lucide-react';

const DEMO_PATIENTS: Patient[] = [
  {
    id: 'pat-del-001',
    tenant_id: 'org-apollo-delhi',
    full_name: 'Vikram Malhotra',
    uhid: 'DEL-2024-8101',
    abha_id: 'vikram.malhotra@abdm',
    primary_diabetologist: 'Dr. Rajesh Sharma, MD',
    year_of_birth: 1968,
    biological_sex: 'M',
    phone_masked: '+91 98111*** **123',
    status: 'ACTIVE',
    merged_into_id: null,
    created_at: '2024-01-10T10:00:00Z',
    updated_at: '2026-10-15T14:30:00Z',
  },
  {
    id: 'pat-del-002',
    tenant_id: 'org-apollo-delhi',
    full_name: 'Vikram K. Malhotra',
    uhid: 'DEL-2024-9901',
    abha_id: null,
    primary_diabetologist: 'Dr. Rajesh Sharma, MD',
    year_of_birth: 1968,
    biological_sex: 'M',
    phone_masked: '+91 98111*** **123',
    status: 'ACTIVE',
    merged_into_id: null,
    created_at: '2026-09-01T12:00:00Z',
    updated_at: '2026-09-01T12:00:00Z',
  },
  {
    id: 'pat-mum-001',
    tenant_id: 'tenant-apollo-mumbai',
    full_name: 'Ramesh V. Patel',
    uhid: 'MUM-2024-8921',
    abha_id: 'ramesh.patel@abdm',
    primary_diabetologist: 'Dr. Rajesh Sharma, MD',
    year_of_birth: 1968,
    biological_sex: 'M',
    phone_masked: '+91 98200*** **921',
    status: 'ACTIVE',
    merged_into_id: null,
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  },
];

const DEMO_TIMELINE: PatientTimeline = {
  patient_id: 'pat-del-001',
  uhid: 'DEL-2024-8101',
  full_name: 'Vikram Malhotra',
  total_events: 4,
  is_diagnostic_device: false,
  disclaimer:
    'Non-Device Clinical Decision Support. All historical values trace to certified laboratory artifacts. Registered Medical Practitioner retains final clinical judgment.',
  events: [
    {
      event_id: 'obs-001',
      patient_id: 'pat-del-001',
      event_type: 'LAB_OBSERVATION',
      observation_code: '4548-4',
      observation_name: 'Hemoglobin A1c (HbA1c)',
      raw_value: '8.8',
      raw_unit: '%',
      canonical_value: 8.8,
      canonical_unit: '%',
      source_system: 'LIMS-DrLalPath',
      source_lab_name: 'Dr. Lal PathLabs National Reference Lab, Rohini',
      source_artifact_sha256: '4b6c38210f9e917d05779c1e1bc2a94567ef091a1420b923101c59bb7e934a12',
      effective_time: '2026-10-10T08:15:00Z',
      recorded_time: '2026-10-10T14:20:00Z',
      received_time: '2026-10-10T16:05:00Z',
      available_time: '2026-10-10T16:10:00Z',
      days_since_observation: 28,
      freshness_status: 'CURRENT',
      is_out_of_bounds: false,
    },
    {
      event_id: 'obs-002',
      patient_id: 'pat-del-001',
      event_type: 'LAB_OBSERVATION',
      observation_code: '2339-0',
      observation_name: 'Fasting Plasma Glucose',
      raw_value: '178.0',
      raw_unit: 'mg/dL',
      canonical_value: 178.0,
      canonical_unit: 'mg/dL',
      source_system: 'LIMS-DrLalPath',
      source_lab_name: 'Dr. Lal PathLabs National Reference Lab, Rohini',
      source_artifact_sha256: '4b6c38210f9e917d05779c1e1bc2a94567ef091a1420b923101c59bb7e934a12',
      effective_time: '2026-10-10T08:15:00Z',
      recorded_time: '2026-10-10T14:20:00Z',
      received_time: '2026-10-10T16:05:00Z',
      available_time: '2026-10-10T16:10:00Z',
      days_since_observation: 28,
      freshness_status: 'CURRENT',
      is_out_of_bounds: false,
    },
    {
      event_id: 'obs-003',
      patient_id: 'pat-del-001',
      event_type: 'VITAL_SIGN',
      observation_code: '8480-6',
      observation_name: 'Systolic Blood Pressure',
      raw_value: '142',
      raw_unit: 'mmHg',
      canonical_value: 142.0,
      canonical_unit: 'mmHg',
      source_system: 'Outpatient-HIS',
      source_lab_name: 'Apollo OPD Vitals Room 4',
      source_artifact_sha256: '7812938102938102938102938102938102938102938102938102938102938102',
      effective_time: '2026-10-12T10:15:00Z',
      recorded_time: '2026-10-12T10:20:00Z',
      received_time: '2026-10-12T10:22:00Z',
      available_time: '2026-10-12T10:25:00Z',
      days_since_observation: 26,
      freshness_status: 'CURRENT',
      is_out_of_bounds: false,
    },
    {
      event_id: 'obs-004',
      patient_id: 'pat-del-001',
      event_type: 'LAB_OBSERVATION',
      observation_code: '4548-4',
      observation_name: 'Hemoglobin A1c (HbA1c)',
      raw_value: '7.4',
      raw_unit: '%',
      canonical_value: 7.4,
      canonical_unit: '%',
      source_system: 'Apollo-LIS',
      source_lab_name: 'Apollo Hospitals Central Pathology Lab',
      source_artifact_sha256: '127ef9a81230491823048a091823094812309812409812309812039812093812',
      effective_time: '2025-10-05T08:30:00Z',
      recorded_time: '2025-10-05T12:00:00Z',
      received_time: '2025-10-05T13:10:00Z',
      available_time: '2025-10-05T13:15:00Z',
      days_since_observation: 398,
      freshness_status: 'STALE',
      is_out_of_bounds: false,
    },
  ],
};

const DEMO_DUPLICATES: DuplicateCandidate[] = [
  {
    candidate_id: 'dup-001',
    tenant_id: 'org-apollo-delhi',
    patient_a: DEMO_PATIENTS[0],
    patient_b: DEMO_PATIENTS[1],
    match_type: 'DETERMINISTIC_PHONE_YOB',
    confidence_score: 0.98,
    status: 'PENDING_REVIEW',
    detected_at: '2026-09-01T12:00:00Z',
  },
];

const DEMO_MED_LEDGER: PatientMedicationLedger = {
  patient_id: 'pat-del-001',
  tenant_id: 'org-apollo-delhi',
  total_events: 4,
  active_regimens_count: 3,
  is_diagnostic: false,
  statutory_disclaimer:
    'Non-Device Clinical Decision Support. All historical values trace to certified laboratory artifacts. Registered Medical Practitioner retains final clinical judgment.',
  events: [
    {
      event_id: 'med-001',
      patient_id: 'pat-del-001',
      tenant_id: 'org-apollo-delhi',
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
      patient_id: 'pat-del-001',
      tenant_id: 'org-apollo-delhi',
      medication_name: 'Empagliflozin',
      brand_name: 'Jardiance',
      rxnorm_cui: '1545653',
      atc_code: 'A10BK03',
      drug_class: 'SGLT2i',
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
      prescriber_name: 'Dr. Rajesh Sharma, MD',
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
      patient_id: 'pat-del-001',
      tenant_id: 'org-apollo-delhi',
      medication_name: 'Glimepiride',
      brand_name: 'Amaryl',
      rxnorm_cui: '25789',
      atc_code: 'A10BB12',
      drug_class: 'Sulfonylurea',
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
      prescriber_name: 'Dr. Rajesh Sharma, MD',
      reason_for_change: 'De-escalated to prevent hypoglycemia',
      is_active: false,
      is_inferred_ingestion: false,
      confidence_score: 1.0,
      provenance_hash: '7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9a8b',
      idempotency_key: 'idemp-glimepiride-stop-001',
      created_at: '2026-10-15T09:31:00Z',
      is_diagnostic: false,
    },
    {
      event_id: 'med-004',
      patient_id: 'pat-del-001',
      tenant_id: 'org-apollo-delhi',
      medication_name: 'Metformin',
      brand_name: 'Glycomet',
      rxnorm_cui: '6809',
      event_type: 'DISPENSING',
      evidence_tier: '2_DISPENSING',
      timestamps: {
        effective_time: '2026-10-15T12:00:00Z',
        recorded_time: '2026-10-15T12:00:00Z',
        received_time: '2026-10-15T12:15:00Z',
        available_time: '2026-10-15T12:15:00Z',
      },
      dose: 500,
      dose_unit: 'mg',
      frequency: 'BID',
      route: 'ORAL',
      source_system: 'Apollo-Pharmacy-Fulfillment',
      is_active: true,
      is_inferred_ingestion: false,
      confidence_score: 1.0,
      provenance_hash: '6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9a8b7c',
      idempotency_key: 'idemp-metformin-disp-001',
      created_at: '2026-10-15T12:15:00Z',
      is_diagnostic: false,
    },
  ],
};

const DEMO_PRE_VISIT_SUMMARY: PreVisitSummary = {
  patient_id: 'pat-del-001',
  tenant_id: 'org-apollo-delhi',
  uhid: 'DEL-2024-8101',
  full_name: 'Vikram Malhotra',
  age: 58,
  biological_sex: 'M',
  phone_masked: '+91 98111*** **123',
  abha_id: 'vikram.malhotra@abdm',
  primary_diabetologist: 'Dr. Rajesh Sharma, MD',
  generated_at: new Date().toISOString(),
  trajectory_glance: {
    latest_hba1c: 8.8,
    baseline_hba1c: 7.4,
    hba1c_delta: 1.4,
    latest_hba1c_date: '2026-10-10',
    latest_egfr: 64,
    latest_egfr_date: '2026-10-10',
    egfr_slope_24m: -4.5,
    latest_bp: '142/88',
    mean_sbp_90d: 138,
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
    coverage_guarantee: '90% Empirical Coverage (Split Conformal Guarantee)',
    is_sufficient: true,
    abstention_reasons: [],
    approved_reasons: [
      'Elevated HbA1c trajectory (8.8%) statistically associated with higher risk of prospective glycemic drift.',
      'Prescription refill gap detected (estimated PDC 68%); secondary non-adherence suspected.',
    ],
    actionable_checklist: [
      'Review oral antihyperglycemic regimen intensification (consider SGLT2i/GLP-1RA).',
      'Screen for Metformin GI tolerability issues or dosage timing.',
      'Order repeat HbA1c and metabolic panel in 6 weeks.',
    ],
    is_diagnostic: false,
    statutory_watermark:
      'Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device under US FDA 520(o) and CDSCO Medical Device Rules 2017.',
  },
  active_regimens: [
    {
      drug_concept_id: 'RX-6809',
      brand_or_molecule_name: 'Metformin Hydrochloride 500mg',
      dosage_and_frequency: '500 mg BD (Twice daily)',
      evidence_tier: 'TIER_1_PRESCRIPTION',
      is_inferred_ingestion: false,
      start_date: '2026-01-15',
      days_of_supply: 90,
    },
    {
      drug_concept_id: 'RX-274783',
      brand_or_molecule_name: 'Empagliflozin 10mg',
      dosage_and_frequency: '10 mg OD (Once daily)',
      evidence_tier: 'TIER_1_PRESCRIPTION',
      is_inferred_ingestion: false,
      start_date: '2026-06-10',
      days_of_supply: 90,
    },
  ],
  recent_labs: [
    {
      observation_id: 'obs-001',
      test_name: 'Hemoglobin A1c (HbA1c)',
      canonical_value: 8.8,
      canonical_unit: '%',
      effective_time: '2026-10-10T08:15:00Z',
      recorded_time: '2026-10-10T14:20:00Z',
      lab_facility_name: 'Dr. Lal PathLabs National Reference Lab, Rohini',
      is_abnormal: true,
    },
    {
      observation_id: 'obs-002',
      test_name: 'Fasting Plasma Glucose',
      canonical_value: 178,
      canonical_unit: 'mg/dL',
      effective_time: '2026-10-10T08:15:00Z',
      recorded_time: '2026-10-10T14:20:00Z',
      lab_facility_name: 'Dr. Lal PathLabs National Reference Lab, Rohini',
      is_abnormal: true,
    },
  ],
  has_quarantine_records: false,
  regulatory_classification: 'Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)',
  is_diagnostic: false,
  statutory_disclaimer:
    'Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device under US FDA 520(o) and CDSCO Medical Device Rules 2017.',
};

export const App: FC = () => {
  const [viewMode, setViewMode] = useState<'diarisk' | 'enterprise'>(() => {
    if (typeof window !== 'undefined') {
      const params = new URLSearchParams(window.location.search);
      if (params.get('view') === 'enterprise') return 'enterprise';
      if (params.get('view') === 'diarisk') return 'diarisk';
      const saved = localStorage.getItem('diarisk_view_mode');
      if (saved === 'enterprise' || saved === 'diarisk') return saved;
    }
    const metaEnv = (import.meta as unknown as { env?: { MODE?: string } })?.env;
    if (metaEnv?.MODE === 'test') {
      return 'enterprise';
    }
    return 'diarisk';
  });

  const handleSwitchMode = (mode: 'diarisk' | 'enterprise') => {
    setViewMode(mode);
    if (typeof window !== 'undefined') {
      localStorage.setItem('diarisk_view_mode', mode);
    }
  };

  // Browser path routing state for Vercel SPA direct links and navigation
  const [currentPath, setCurrentPath] = useState<string>(() => {
    if (typeof window !== 'undefined') {
      return window.location.pathname || '/';
    }
    return '/';
  });

  useEffect(() => {
    const handlePopState = () => {
      setCurrentPath(window.location.pathname);
    };
    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  const navigateTo = (path: string) => {
    if (typeof window !== 'undefined') {
      window.history.pushState({}, '', path);
      setCurrentPath(path);
    }
  };

  const [selectedRoute, setSelectedRoute] = useState<string>('PG-PAT-03');
  const [activeWindow, setActiveWindow] = useState<'6m' | '12m' | '24m' | 'all'>('24m');
  const [activeTab, setActiveTab] = useState<'dashboard' | 'consultation' | 'registry' | 'timeline' | 'medications' | 'portal' | 'model' | 'interop'>('consultation');
  const [isDuplicateModalOpen, setIsDuplicateModalOpen] = useState(false);
  const [isImportWizardOpen, setIsImportWizardOpen] = useState(false);
  const [isPreVisitModalOpen, setIsPreVisitModalOpen] = useState(false);
  const [isDispositionModalOpen, setIsDispositionModalOpen] = useState(false);
  const [dispositionPatientId, setDispositionPatientId] = useState<string>('pat-del-001');
  const [preVisitSummary, setPreVisitSummary] = useState<PreVisitSummary | null>(null);
  const [patients, setPatients] = useState<Patient[]>(DEMO_PATIENTS);
  const [duplicates, setDuplicates] = useState<DuplicateCandidate[]>(DEMO_DUPLICATES);
  const [medLedger] = useState<PatientMedicationLedger>(DEMO_MED_LEDGER);

  const handleOpenPreVisitSummary = async (patientId: string) => {
    try {
      const summary = await apiClient.getPreVisitSummary(patientId);
      setPreVisitSummary(summary);
      setIsPreVisitModalOpen(true);
    } catch (_err) {
      // Fallback for offline demo
      setPreVisitSummary(DEMO_PRE_VISIT_SUMMARY);
      setIsPreVisitModalOpen(true);
    }
  };

  const handleOpenDisposition = (patientId: string) => {
    setDispositionPatientId(patientId);
    setIsDispositionModalOpen(true);
  };

  const handleMergeConfirm = async (sourceId: string, targetId: string, _reason: string) => {
    setPatients((prev) =>
      prev.map((p) =>
        p.id === sourceId ? { ...p, status: 'MERGED' as const, merged_into_id: targetId } : p
      )
    );
    setDuplicates((prev) => prev.filter((d) => d.patient_b.id !== sourceId));
  };

  // 1. Direct path routing: Research Workflow journey (/workflow)
  if (currentPath === '/workflow' || currentPath.startsWith('/workflow')) {
    return (
      <WorkflowView
        onNavigateToDashboard={() => navigateTo('/')}
        onSelectPatient={(id) => navigateTo(`/patients/${id}/overview`)}
      />
    );
  }

  // 2. Direct path routing: Patient Selection & 8-Section Workspace (/patients /patients/:patientId/:section?)
  if (currentPath.startsWith('/patients')) {
    const parts = currentPath.split('/').filter(Boolean); // e.g. ['patients', 'DP001234', 'health-timeline']
    const patientId = parts[1] || 'DP001234';
    const sectionCandidate = (parts[2] || 'overview') as PatientSection;
    const validSections: PatientSection[] = [
      'overview',
      'health-timeline',
      'medication-response',
      'risk-prediction',
      'early-warnings',
      'data-quality',
      'complication-risk',
      'care-plan',
    ];
    const section = validSections.includes(sectionCandidate) ? sectionCandidate : 'overview';

    return (
      <PatientWorkspaceLayout
        currentPatientId={patientId}
        initialSection={section}
        onNavigateToWorkflow={() => navigateTo('/workflow')}
        onNavigateToPatients={() => navigateTo('/patients')}
        onSelectPatient={(id) => navigateTo(`/patients/${id}/${section}`)}
      />
    );
  }

  // 3. Default viewMode is 'diarisk' (or 'enterprise' in test mode)
  if (viewMode === 'diarisk') {
    return (
      <DiaRiskDashboardView
        onSwitchToEnterprise={() => handleSwitchMode('enterprise')}
        onNavigateToWorkflow={() => navigateTo('/workflow')}
        onNavigateToPatients={() => navigateTo('/patients')}
      />
    );
  }

  return (
    <div className="min-h-screen bg-surface-bg text-slate-900 flex flex-col font-clinical">
      {/* View Mode Banner in Enterprise view */}
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 text-white text-xs px-4 py-2 flex items-center justify-between border-b border-slate-800">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span className="font-bold text-slate-200">Enterprise Console Active</span>
          <span className="text-slate-400 hidden sm:inline">• Multi-tab clinical records & admin services</span>
        </div>
        <button
          onClick={() => handleSwitchMode('diarisk')}
          className="bg-blue-600 hover:bg-blue-500 text-white font-bold px-3 py-1 rounded text-xs transition-colors flex items-center gap-1.5 shadow-xs"
        >
          <span>🌟 Switch to DiaRisk AI Dashboard</span>
        </button>
      </div>

      {/* 1. Header Shell */}
      <HeaderShell
        clinicName="Apollo Sugar Clinic (Mumbai Central)"
        userName="Dr. Rajesh Sharma, MD"
        userRole="ROLE_CLINICIAN_RMP"
        onSearchClick={() => alert('Search palette opened (Cmd+K)')}
      />

      {/* Navigation Tab Bar */}
      <div className="bg-white border-b border-surface-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex gap-6">
          <button
            onClick={() => setActiveTab('dashboard')}
            data-testid="nav-dashboard-btn"
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'dashboard'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Clock className="w-4 h-4" />
            Outpatient Review Queue
          </button>
          <button
            onClick={() => setActiveTab('consultation')}
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'consultation'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Activity className="w-4 h-4" />
            Consultation Workspace
          </button>
          <button
            onClick={() => setActiveTab('registry')}
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'registry'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Users className="w-4 h-4" />
            Patient Directory ({patients.length})
          </button>
          <button
            onClick={() => setActiveTab('timeline')}
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'timeline'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <LineChart className="w-4 h-4" />
            Longitudinal Timeline
          </button>
          <button
            onClick={() => setActiveTab('medications')}
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'medications'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Pill className="w-4 h-4" />
            Medication Ledger
          </button>
          <button
            onClick={() => setActiveTab('portal')}
            data-testid="nav-portal-btn"
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'portal'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <span className="text-sm">📱</span>
            Patient PWA
          </button>
          <button
            onClick={() => setActiveTab('model')}
            data-testid="nav-model-btn"
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'model'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <span className="text-sm">🧠</span>
            Model & Shadow Mode
          </button>
          <button
            onClick={() => setActiveTab('interop')}
            data-testid="nav-interop-btn"
            className={`py-3 text-sm font-semibold border-b-2 flex items-center gap-2 transition-colors ${
              activeTab === 'interop'
                ? 'border-brand-primary text-brand-primary'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <span className="text-sm">🌐</span>
            FHIR & ABDM Interop
          </button>
        </div>
      </div>

      {/* 2. Main Workspace Body */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 flex flex-col gap-6">
        {activeTab === 'dashboard' && (
          <ClinicianDashboardView
            onSelectPatient={(_patientId) => setActiveTab('timeline')}
            onOpenPreVisitSummary={handleOpenPreVisitSummary}
            onOpenDisposition={handleOpenDisposition}
          />
        )}

        {activeTab === 'registry' && (
          <PatientDirectory
            patients={patients}
            onSelectPatient={() => setActiveTab('timeline')}
            onOpenDuplicateQueue={() => setIsDuplicateModalOpen(true)}
            pendingDuplicateCount={duplicates.length}
          />
        )}

        {activeTab === 'timeline' && (
          <LongitudinalTimelineView
            timeline={DEMO_TIMELINE}
            onBack={() => setActiveTab('registry')}
          />
        )}

        {activeTab === 'medications' && (
          <MedicationLedgerView
            ledger={medLedger}
            onOpenImportWizard={() => setIsImportWizardOpen(true)}
            onRefresh={() => {}}
          />
        )}

        {activeTab === 'portal' && (
          <PatientPortalView
            patientId="pat-del-001"
            onNavigateToStaffRoster={() => setActiveTab('dashboard')}
          />
        )}

        {activeTab === 'model' && (
          <ModelStatusDashboard />
        )}

        {activeTab === 'interop' && (
          <AbdmFhirConsole />
        )}

        {activeTab === 'consultation' && (
          <>
            {/* Workspace Sub-header / Patient Profile Banner */}
            <section
              data-testid="patient-header-banner"
              className="bg-surface-card rounded-lg border border-surface-border p-4 shadow-sm flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4"
            >
              <div>
                <div className="flex items-center gap-2">
                  <h1 className="text-lg font-bold text-slate-900">Ramesh V. Patel</h1>
                  <Badge variant="neutral" size="sm">UHID: MUM-2024-8921</Badge>
                  <Badge variant="info" size="sm">Active Outpatient</Badge>
                </div>
                <p className="text-xs text-slate-500 mt-1">
                  58y Male • YOB: 1968 • Masked Mobile: +91 98*** **210 • BMI: 27.4 kg/m² • Primary Diabetologist: Dr. R. Sharma
                </p>
              </div>

              <div className="flex items-center gap-2 self-stretch sm:self-auto">
                <Button
                  variant="outline"
                  size="sm"
                  data-testid="patient-vitals-intake-btn"
                  onClick={() => alert('Vitals Intake Modal Opened')}
                >
                  Intake Vitals
                </Button>
                <Button
                  variant="primary"
                  size="sm"
                  data-testid="patient-active-encounter-btn"
                  onClick={() => alert('Active Consultation Documentation Active')}
                >
                  Document Visit
                </Button>
              </div>
            </section>

            {/* 4-Card Glanceable Summary Grid */}
            <section className="grid grid-cols-2 lg:grid-cols-4 gap-4" data-testid="glanceable-summary-header">
              <MetricCard
                title="Latest HbA1c"
                value="8.4"
                unit="%"
                status="critical"
                statusText="Uncontrolled"
                subtitle="14 Oct 2024 • Apollo Diagnostics"
                data-testid="metric-card-hba1c"
              />
              <MetricCard
                title="Renal (eGFR)"
                value="64"
                unit="mL/min/1.73m²"
                status="review"
                statusText="Stage G2"
                subtitle="Annual slope: -2.8 mL/min/yr"
                data-testid="metric-card-egfr"
              />
              <MetricCard
                title="Blood Pressure"
                value="138/84"
                unit="mmHg"
                status="review"
                statusText="Stage 1 HTN"
                subtitle="Sitting • Manual Sphygmomanometer"
                data-testid="metric-card-bp"
              />
              <MetricCard
                title="Med Adherence (PDC)"
                value="82"
                unit="%"
                status="stable"
                statusText="PDC >= 80%"
                subtitle="5-Tier Verified Ingestion Log"
                data-testid="metric-card-adherence"
              />
            </section>

            {/* Longitudinal Trajectory Canvas (SVG Visualization Area) */}
            <section
              data-testid="trajectory-workspace"
              className="bg-surface-card rounded-lg border border-surface-border shadow-sm p-4 flex flex-col gap-4"
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-surface-border pb-3">
                <div>
                  <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <Activity className="w-4 h-4 text-brand-primary" aria-hidden="true" />
                    <span>Longitudinal Glycemic & Medication Trajectory</span>
                  </h2>
                  <p className="text-xs text-slate-500">
                    Multi-year laboratory observations synchronized with 5-tier medication semantics.
                  </p>
                </div>

                {/* Time Window Selectors */}
                <div className="flex items-center gap-1 bg-slate-100 p-0.5 rounded border border-slate-200">
                  {(['6m', '12m', '24m', 'all'] as const).map((w) => (
                    <button
                      key={w}
                      data-testid={`time-window-${w}-btn`}
                      onClick={() => setActiveWindow(w)}
                      className={`text-xs px-2.5 py-1 rounded font-medium transition-colors ${
                        activeWindow === w
                          ? 'bg-white text-slate-900 shadow-xs'
                          : 'text-slate-600 hover:text-slate-900'
                      }`}
                    >
                      {w.toUpperCase()}
                    </button>
                  ))}
                </div>
              </div>

              {/* SVG Trajectory Canvas Mock */}
              <div
                data-testid="longitudinal-canvas"
                className="w-full h-48 bg-slate-50 border border-slate-200 rounded flex items-center justify-center relative overflow-hidden"
              >
                <div className="text-center p-4">
                  <Clock className="w-6 h-6 text-slate-400 mx-auto mb-2" />
                  <p className="text-xs font-medium text-slate-700">
                    Longitudinal Canvas Active (Window: {activeWindow.toUpperCase()})
                  </p>
                  <p className="text-[11px] text-slate-500 mt-1">
                    Displaying 18 discrete encounters across HbA1c, fasting plasma glucose, and 5-tier medication ledger.
                  </p>
                </div>
              </div>

              {/* Medication Swimlanes */}
              <div className="border-t border-surface-border pt-3">
                <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wide mb-2">
                  Active Regimen & 5-Tier Semantic Ledger
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
                  <div className="p-2.5 bg-slate-50 border border-slate-200 rounded text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-800">Metformin 1000mg ER</span>
                      <Badge variant="stable" size="sm">PDC: 91%</Badge>
                    </div>
                    <p className="text-[11px] text-slate-500 mt-0.5">Tier 5: Verified Ingestion • Oral BID</p>
                  </div>

                  <div className="p-2.5 bg-slate-50 border border-slate-200 rounded text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-800">Dapagliflozin 10mg</span>
                      <Badge variant="stable" size="sm">PDC: 84%</Badge>
                    </div>
                    <p className="text-[11px] text-slate-500 mt-0.5">Tier 2: Pharmacy Dispensed • Oral OD</p>
                  </div>

                  <div className="p-2.5 bg-slate-50 border border-slate-200 rounded text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-800">Glimepiride 2mg</span>
                      <Badge variant="review" size="sm">PDC: 71%</Badge>
                    </div>
                    <p className="text-[11px] text-slate-500 mt-0.5">Tier 4: Patient Self-Report • Refill Lag 14d</p>
                  </div>
                </div>
              </div>
            </section>

            {/* Route Inventory Navigation & Architecture Explorer */}
            <section
              data-testid="route-inventory-explorer"
              className="bg-surface-card rounded-lg border border-surface-border shadow-sm p-4"
            >
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <Database className="w-4 h-4 text-brand-primary" aria-hidden="true" />
                    <span>Frozen Application Sitemap & Route Matrix (V2-P07 / V2-P11)</span>
                  </h3>
                  <p className="text-xs text-slate-500">
                    11 Authoritative client routes and 20 API endpoints with strict role-based access control.
                  </p>
                </div>
              </div>

              <div className="overflow-x-auto border border-surface-border rounded">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="bg-slate-50 text-slate-700 font-semibold border-b border-surface-border">
                      <th className="p-2.5">Route ID</th>
                      <th className="p-2.5">Title</th>
                      <th className="p-2.5">Path</th>
                      <th className="p-2.5">Section</th>
                      <th className="p-2.5">Required Role(s)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-surface-border">
                    {APP_ROUTES.map((route) => (
                      <tr
                        key={route.id}
                        onClick={() => setSelectedRoute(route.id)}
                        className={`cursor-pointer hover:bg-slate-50 transition-colors ${
                          selectedRoute === route.id ? 'bg-blue-50/60 font-medium' : ''
                        }`}
                      >
                        <td className="p-2.5 font-mono text-[11px] text-slate-600">{route.id}</td>
                        <td className="p-2.5 font-semibold text-slate-900">{route.title}</td>
                        <td className="p-2.5 font-mono text-slate-600 text-[11px]">{route.path}</td>
                        <td className="p-2.5">
                          <Badge variant="neutral" size="sm">{route.section}</Badge>
                        </td>
                        <td className="p-2.5 text-slate-600 text-[11px]">
                          {route.allowedRoles.join(', ')}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}
      </main>

      {/* Duplicate Resolution Modal */}
      {isDuplicateModalOpen && (
        <DuplicateReviewModal
          candidates={duplicates}
          onClose={() => setIsDuplicateModalOpen(false)}
          onConfirmMerge={handleMergeConfirm}
        />
      )}

      {/* Medication Import Wizard Modal */}
      {isImportWizardOpen && (
        <MedicationImportWizard
          onClose={() => setIsImportWizardOpen(false)}
          onImportComplete={(_job) => {}}
        />
      )}

      {/* Pre-Visit Summary Modal */}
      {isPreVisitModalOpen && (
        <PreVisitSummaryModal
          isOpen={isPreVisitModalOpen}
          onClose={() => setIsPreVisitModalOpen(false)}
          summary={preVisitSummary}
          onOpenTimeline={(_patientId) => {
            setIsPreVisitModalOpen(false);
            setActiveTab('timeline');
          }}
          onAcknowledge={() => setIsPreVisitModalOpen(false)}
          onOpenDisposition={handleOpenDisposition}
        />
      )}

      {/* Clinical Review & Care Plan Disposition Modal (V2-P41) */}
      {isDispositionModalOpen && (
        <ClinicalReviewDispositionModal
          isOpen={isDispositionModalOpen}
          onClose={() => setIsDispositionModalOpen(false)}
          summary={preVisitSummary}
          patientId={dispositionPatientId}
          onSuccess={(_review) => {}}
        />
      )}

      {/* 3. Permanent Statutory Watermark Footer */}
      <StatutoryDisclaimer />
    </div>
  );
};
