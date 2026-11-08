import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { ModelStatusDashboard } from '../components/inference/ModelStatusDashboard';
import { apiClient } from '../api/client';
import type {
  PinnedModelMetadata,
  ConcordanceAnalyticsResponse,
  ShadowInferenceLogEntry,
  InferencePredictionResponse,
} from '../api/types';

const MOCK_MODEL_INFO: PinnedModelMetadata = {
  model_name: 'MIND-DM Medication-Aware Longitudinal Deterioration Champion',
  model_version: 'v2.0-parsimonious-catboost-trial01',
  hyperparameter_hash: 'SHA256:d82e14a87b1c349e5d9c0e2a3f7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b',
  architecture_family: 'Gradient Boosted Decision Trees (CatBoost Parsimonious)',
  calibration_method: 'Temperature Scaling (Validation-only)',
  calibration_temperature: 0.849,
  conformal_alpha: 0.10,
  conformal_coverage_guarantee_pct: 90.0,
  conformal_quantile: 0.849,
  cutoff_thresholds: {
    red_alert: 0.75,
    amber_lower: 0.10,
    green_upper: 0.10,
  },
  feature_count: 36,
  feature_names: ['age', 'gender', 'baseline_hba1c'],
  regulatory_classification: 'Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO MDR 2017)',
  operational_mode: 'SHADOW_MODE',
  is_circuit_breaker_active: false,
  sovereign_hosting_region: 'Cloudflare Edge (India PoPs) & Zoho Cloud (Chennai/Mumbai Data Centers)',
};

const MOCK_ANALYTICS: ConcordanceAnalyticsResponse = {
  total_shadow_evaluations: 142,
  evaluated_count: 138,
  abstained_count: 4,
  fallback_count: 0,
  concordant_count: 135,
  discordant_count: 7,
  pending_review_count: 0,
  concordance_rate_pct: 95.1,
  mean_latency_ms: 4.8,
  p95_latency_ms: 12.4,
  circuit_breaker_active: false,
  operational_mode: 'SHADOW_MODE',
};

const MOCK_SHADOW_LOGS: ShadowInferenceLogEntry[] = [
  {
    log_id: 'shdw-001',
    timestamp: '2026-11-08T09:15:00Z',
    tenant_id: 'org-apollo-delhi',
    pseudonymized_patient_id: 'ANON-PAT-9F2B8C4D',
    model_version: 'v2.0-parsimonious-catboost-trial01',
    feature_hash: 'a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2',
    calibrated_risk_score: 0.824,
    clinical_tier: 'RED',
    conformal_set: [1],
    latency_ms: 3.8,
    is_fallback: false,
    shadow_mode: true,
    concordance_status: 'CONCORDANT',
    zero_phi_verified: true,
  },
  {
    log_id: 'shdw-002',
    timestamp: '2026-11-08T09:12:00Z',
    tenant_id: 'org-apollo-delhi',
    pseudonymized_patient_id: 'ANON-PAT-7E4A1D9C',
    model_version: 'v2.0-parsimonious-catboost-trial01',
    feature_hash: 'b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3',
    calibrated_risk_score: 0.042,
    clinical_tier: 'GREEN',
    conformal_set: [0],
    latency_ms: 2.9,
    is_fallback: false,
    shadow_mode: true,
    concordance_status: 'PENDING_REVIEW',
    zero_phi_verified: true,
  },
];

const MOCK_SIM_RESULT: InferencePredictionResponse = {
  evaluation_id: 'eval-sim-001',
  patient_id: 'ANON-SIMULATED-PATIENT',
  model_version: 'v2.0-parsimonious-catboost-trial01',
  calibrated_risk_score: 0.842,
  uncalibrated_risk_score: 0.811,
  clinical_tier: 'RED',
  conformal_prediction_set: [1],
  conformal_confidence_level: 0.90,
  is_conformal_singleton: true,
  is_sufficient: true,
  data_sufficiency_status: 'SUFFICIENT',
  abstention_reasons: [],
  approved_explanation: 'High prospective risk score (0.84) observed. Glycaemic drift is statistically associated with deterioration.',
  top_attributions: [
    {
      feature_name: 'baseline_hba1c',
      feature_value: 8.8,
      importance_weight: 0.35,
      observational_interpretation: 'Baseline HbA1c of 8.8% is statistically associated with prospective trajectory outcome.',
    },
  ],
  latency_ms: 4.1,
  is_fallback: false,
  fallback_reason: null,
  shadow_mode: true,
  statutory_disclaimer: 'NON-DEVICE CLINICAL DECISION SUPPORT: Observational statistical attribution only.',
  is_diagnostic: false,
};

describe('V2-P43 Model API & Shadow-Mode Dashboard Components', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.spyOn(apiClient, 'getModelInfo').mockResolvedValue(MOCK_MODEL_INFO);
    vi.spyOn(apiClient, 'getShadowConcordance').mockResolvedValue(MOCK_ANALYTICS);
    vi.spyOn(apiClient, 'listShadowLogs').mockResolvedValue(MOCK_SHADOW_LOGS);
    vi.spyOn(apiClient, 'predictInference').mockResolvedValue(MOCK_SIM_RESULT);
    vi.spyOn(apiClient, 'toggleCircuitBreaker').mockResolvedValue({
      status: 'success',
      circuit_breaker_active: true,
      message: 'Circuit breaker is ACTIVE. Traffic routed to resilient fallback.',
    });
  });

  it('renders pinned champion model specifications and shadow mode status', async () => {
    render(<ModelStatusDashboard />);

    await waitFor(() => {
      expect(screen.getByText('Model API & Shadow-Mode Gateway')).toBeInTheDocument();
    });

    expect(screen.getByText('SHADOW MODE ACTIVE')).toBeInTheDocument();
    expect(screen.getByText('v2.0-parsimonious-catboost-trial01')).toBeInTheDocument();
    expect(screen.getByText(/Temperature Scaling \(Validation-only\) \(T = 0\.849\)/)).toBeInTheDocument();
    expect(screen.getByText(/α = 0\.1 \(≥ 90% Coverage Bound\)/)).toBeInTheDocument();
    expect(screen.getByText(/Cloudflare Edge \(India PoPs\) & Zoho Cloud/)).toBeInTheDocument();
    expect(screen.getByTestId('statutory-disclaimer-watermark')).toBeInTheDocument();
  });

  it('renders concordance analytics KPIs and latency metrics', async () => {
    render(<ModelStatusDashboard />);

    await waitFor(() => {
      expect(screen.getByText('142')).toBeInTheDocument();
    });

    expect(screen.getByText('95.1%')).toBeInTheDocument();
    expect(screen.getByText('4.8 ms')).toBeInTheDocument();
    expect(screen.getByText(/< 50 ms \(Avg: 4\.8 ms\)/)).toBeInTheDocument();
  });

  it('renders zero-PHI shadow execution ledger with pseudonymized IDs', async () => {
    render(<ModelStatusDashboard />);

    await waitFor(() => {
      expect(screen.getByTestId('shadow-logs-table')).toBeInTheDocument();
    });

    expect(screen.getByText('ANON-PAT-9F2B8C4D')).toBeInTheDocument();
    expect(screen.getByText('ANON-PAT-7E4A1D9C')).toBeInTheDocument();
    expect(screen.getAllByText('🔒 Zero-PHI')).toHaveLength(2);
    expect(screen.getByText('82.4%')).toBeInTheDocument();
    expect(screen.getByText('4.2%')).toBeInTheDocument();
  });

  it('executes live inference simulation and displays conformal prediction set', async () => {
    render(<ModelStatusDashboard />);

    await waitFor(() => {
      expect(screen.getByTestId('btn-run-sim')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId('btn-run-sim'));

    await waitFor(() => {
      expect(screen.getByTestId('sim-result-card')).toBeInTheDocument();
    });

    expect(screen.getByText('TIER: RED')).toBeInTheDocument();
    expect(screen.getByText('84.2%')).toBeInTheDocument();
    expect(screen.getAllByText('{ 1 }').length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/Singleton \(90% Confident\)/)).toBeInTheDocument();
    expect(screen.getByText(/High prospective risk score/)).toBeInTheDocument();
  });

  it('toggles circuit breaker for resilient fallback testing', async () => {
    render(<ModelStatusDashboard />);

    await waitFor(() => {
      expect(screen.getByTestId('btn-toggle-circuit-breaker')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId('btn-toggle-circuit-breaker'));

    await waitFor(() => {
      expect(apiClient.toggleCircuitBreaker).toHaveBeenCalledWith(true);
    });
  });
});
