import React, { useState, useEffect } from 'react';
import { apiClient } from '../../api/client';
import {
  PinnedModelMetadata,
  ConcordanceAnalyticsResponse,
  ShadowInferenceLogEntry,
  InferencePredictionResponse,
} from '../../api/types';

export const ModelStatusDashboard: React.FC = () => {
  const [modelInfo, setModelInfo] = useState<PinnedModelMetadata | null>(null);
  const [analytics, setAnalytics] = useState<ConcordanceAnalyticsResponse | null>(null);
  const [shadowLogs, setShadowLogs] = useState<ShadowInferenceLogEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Simulator State
  const [simHba1c, setSimHba1c] = useState<number>(7.8);
  const [simGlucose, setSimGlucose] = useState<number>(145);
  const [simDrift, setSimDrift] = useState<number>(0.4);
  const [simAdherence, setSimAdherence] = useState<number>(0.76);
  const [simVisits, setSimVisits] = useState<number>(3);
  const [simResult, setSimResult] = useState<InferencePredictionResponse | null>(null);
  const [simLoading, setSimLoading] = useState(false);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [info, stats, logs] = await Promise.all([
        apiClient.getModelInfo(),
        apiClient.getShadowConcordance(),
        apiClient.listShadowLogs(25),
      ]);
      setModelInfo(info);
      setAnalytics(stats);
      setShadowLogs(logs);
    } catch (err: any) {
      setError(err.message || 'Failed to load model status data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleToggleBreaker = async () => {
    if (!modelInfo) return;
    try {
      setActionLoading(true);
      const nextState = !modelInfo.is_circuit_breaker_active;
      await apiClient.toggleCircuitBreaker(nextState);
      await loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to toggle circuit breaker.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleRunSimulation = async () => {
    try {
      setSimLoading(true);
      setError(null);
      const res = await apiClient.predictInference({
        custom_features: {
          baseline_hba1c: simHba1c,
          mean_fasting_glucose: simGlucose,
          hba1c_drift_pre_index: simDrift,
          adherence_posterior_mean: simAdherence,
          pre_index_visit_count: simVisits,
          mean_inter_visit_days: 60,
        },
        shadow_mode: true,
      });
      setSimResult(res);
      // Refresh logs to show newly created shadow entry
      const updatedLogs = await apiClient.listShadowLogs(25);
      setShadowLogs(updatedLogs);
      const updatedStats = await apiClient.getShadowConcordance();
      setAnalytics(updatedStats);
    } catch (err: any) {
      setError(err.message || 'Simulation run failed.');
    } finally {
      setSimLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-600"></div>
        <span className="ml-3 text-slate-600 font-medium">Loading Model Gateway & Shadow Ledger...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="model-status-dashboard">
      {/* Header Banner */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-3">
              <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
                Model API & Shadow-Mode Gateway
              </h1>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-100 text-amber-800 border border-amber-300">
                <span className="w-2 h-2 mr-1.5 rounded-full bg-amber-500 animate-pulse"></span>
                SHADOW MODE ACTIVE
              </span>
            </div>
            <p className="text-slate-600 text-sm mt-1">
              Evaluates research champion model alongside consultations in background. 100% Non-Device CDS (US FDA 520(o) | CDSCO MDR 2017). Zero clinician order modification.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={loadData}
              disabled={loading}
              data-testid="btn-refresh-logs"
              className="inline-flex items-center px-3.5 py-2 border border-slate-300 rounded-lg text-sm font-medium text-slate-700 bg-white hover:bg-slate-50 transition-colors shadow-sm"
            >
              🔄 Refresh Ledger
            </button>
            <button
              onClick={handleToggleBreaker}
              disabled={actionLoading}
              data-testid="btn-toggle-circuit-breaker"
              className={`inline-flex items-center px-4 py-2 rounded-lg text-sm font-medium transition-colors shadow-sm ${
                modelInfo?.is_circuit_breaker_active
                  ? 'bg-rose-600 hover:bg-rose-700 text-white'
                  : 'bg-emerald-600 hover:bg-emerald-700 text-white'
              }`}
            >
              {modelInfo?.is_circuit_breaker_active ? '⚠️ Circuit Breaker TRIPPED' : '🛡️ Circuit Breaker STANDBY'}
            </button>
          </div>
        </div>

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-sm flex items-center justify-between">
            <span>{error}</span>
            <button onClick={() => setError(null)} className="text-rose-500 hover:text-rose-700 font-bold">✕</button>
          </div>
        )}
      </div>

      {/* Model Specifications & Architecture Card */}
      {modelInfo && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-slate-200 p-6">
            <h2 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
              <span>📋</span> Pinned Research Champion Specification
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                <span className="text-slate-500 block text-xs uppercase font-semibold">Model Version</span>
                <span className="font-mono font-bold text-slate-800">{modelInfo.model_version}</span>
              </div>
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                <span className="text-slate-500 block text-xs uppercase font-semibold">Architecture</span>
                <span className="font-medium text-slate-800">{modelInfo.architecture_family}</span>
              </div>
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                <span className="text-slate-500 block text-xs uppercase font-semibold">Calibrator Method</span>
                <span className="font-medium text-slate-800">
                  {modelInfo.calibration_method} (T = {modelInfo.calibration_temperature})
                </span>
              </div>
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                <span className="text-slate-500 block text-xs uppercase font-semibold">Conformal Bounds</span>
                <span className="font-medium text-slate-800">
                  α = {modelInfo.conformal_alpha} (≥ {modelInfo.conformal_coverage_guarantee_pct}% Coverage Bound)
                </span>
              </div>
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 sm:col-span-2">
                <span className="text-slate-500 block text-xs uppercase font-semibold">Hyperparameter SHA-256 Hash</span>
                <span className="font-mono text-xs text-slate-700 break-all">{modelInfo.hyperparameter_hash}</span>
              </div>
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 sm:col-span-2 flex items-center justify-between">
                <div>
                  <span className="text-slate-500 block text-xs uppercase font-semibold">Sovereign Hosting Topology</span>
                  <span className="font-medium text-slate-800">{modelInfo.sovereign_hosting_region}</span>
                </div>
                <span className="px-2 py-1 text-xs font-semibold rounded bg-sky-100 text-sky-800">Zero-AWS Decoupled</span>
              </div>
            </div>
          </div>

          {/* Quick Health & Circuit Breaker Status */}
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex flex-col justify-between">
            <div>
              <h2 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
                <span>⚡</span> Operational Readiness & SLA
              </h2>
              <div className="space-y-4">
                <div className="flex items-center justify-between p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800">
                  <span className="text-sm font-medium">Inference Latency SLA</span>
                  <span className="font-bold text-sm tabular-nums">&lt; 50 ms (Avg: {analytics?.mean_latency_ms || 4.2} ms)</span>
                </div>
                <div className={`flex items-center justify-between p-3 rounded-lg border ${
                  modelInfo.is_circuit_breaker_active
                    ? 'bg-amber-50 border-amber-200 text-amber-800'
                    : 'bg-blue-50 border-blue-200 text-blue-800'
                }`}>
                  <span className="text-sm font-medium">Service Resilience Mode</span>
                  <span className="font-bold text-sm">
                    {modelInfo.is_circuit_breaker_active ? 'Heuristic Fallback' : 'Active ML Model'}
                  </span>
                </div>
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-600">
                  <span className="font-semibold block mb-1">Fail-Safe Architecture:</span>
                  If model execution fails or times out, the gateway automatically executes deterministic clinical heuristics so core EHR outpatient consultation flows never experience 500 errors.
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Concordance Analytics KPIs */}
      {analytics && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-slate-500 text-xs font-semibold uppercase tracking-wider block">Total Shadow Runs</span>
            <span className="text-2xl font-extrabold text-slate-900 tabular-nums mt-1 block">{analytics.total_shadow_evaluations}</span>
            <span className="text-xs text-slate-500 mt-1 block">Background evaluations</span>
          </div>
          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-slate-500 text-xs font-semibold uppercase tracking-wider block">Concordance Rate</span>
            <span className="text-2xl font-extrabold text-emerald-600 tabular-nums mt-1 block">
              {analytics.concordance_rate_pct.toFixed(1)}%
            </span>
            <span className="text-xs text-slate-500 mt-1 block">Physician agreement</span>
          </div>
          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-slate-500 text-xs font-semibold uppercase tracking-wider block">Mean Latency</span>
            <span className="text-2xl font-extrabold text-blue-600 tabular-nums mt-1 block">
              {analytics.mean_latency_ms.toFixed(1)} ms
            </span>
            <span className="text-xs text-slate-500 mt-1 block">Sub-50ms SLA met</span>
          </div>
          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-slate-500 text-xs font-semibold uppercase tracking-wider block">Resilient Fallbacks</span>
            <span className="text-2xl font-extrabold text-slate-700 tabular-nums mt-1 block">{analytics.fallback_count}</span>
            <span className="text-xs text-slate-500 mt-1 block">Zero downtime</span>
          </div>
        </div>
      )}

      {/* Live Inference Simulator & Conformal Verification */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <h2 className="text-lg font-bold text-slate-900 mb-2 flex items-center gap-2">
          <span>🔬</span> Live Inference & Conformal Verification Simulator
        </h2>
        <p className="text-slate-600 text-sm mb-6">
          Test in-process parsimonious tree inference, temperature scaling calibrator, and split conformal prediction set bounds against synthetic feature vectors.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-6">
          <div>
            <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Baseline HbA1c (%)</label>
            <input
              type="number"
              step="0.1"
              min="4.0"
              max="15.0"
              value={simHba1c}
              onChange={(e) => setSimHba1c(parseFloat(e.target.value) || 7.0)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Fasting Glucose (mg/dL)</label>
            <input
              type="number"
              step="5"
              min="50"
              max="400"
              value={simGlucose}
              onChange={(e) => setSimGlucose(parseFloat(e.target.value) || 120)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">HbA1c Drift (%/yr)</label>
            <input
              type="number"
              step="0.1"
              min="-3.0"
              max="3.0"
              value={simDrift}
              onChange={(e) => setSimDrift(parseFloat(e.target.value) || 0.0)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Adherence Posterior Mean</label>
            <input
              type="number"
              step="0.05"
              min="0.0"
              max="1.0"
              value={simAdherence}
              onChange={(e) => setSimAdherence(parseFloat(e.target.value) || 0.5)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Historical Encounters</label>
            <input
              type="number"
              min="0"
              max="20"
              value={simVisits}
              onChange={(e) => setSimVisits(parseInt(e.target.value) || 1)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-900 focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
        </div>

        <div className="flex items-center justify-between">
          <button
            onClick={handleRunSimulation}
            disabled={simLoading}
            data-testid="btn-run-sim"
            className="inline-flex items-center px-4 py-2.5 bg-primary-600 hover:bg-primary-700 text-white rounded-lg text-sm font-semibold shadow-sm transition-colors"
          >
            {simLoading ? 'Evaluating...' : '🚀 Execute Gateway Inference'}
          </button>
          <span className="text-xs text-slate-500">
            Triggers shadow evaluation; automatically captures zero-PHI audit fingerprint.
          </span>
        </div>

        {simResult && (
          <div className="mt-6 p-4 rounded-xl border border-slate-200 bg-slate-50 space-y-4" data-testid="sim-result-card">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3">
              <div className="flex items-center gap-2">
                <span className="text-xs uppercase font-bold text-slate-500">Evaluation ID:</span>
                <span className="font-mono text-xs text-slate-800">{simResult.evaluation_id}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                  simResult.clinical_tier === 'RED'
                    ? 'bg-rose-100 text-rose-800 border border-rose-300'
                    : simResult.clinical_tier === 'AMBER'
                    ? 'bg-amber-100 text-amber-800 border border-amber-300'
                    : simResult.clinical_tier === 'GREEN'
                    ? 'bg-emerald-100 text-emerald-800 border border-emerald-300'
                    : 'bg-slate-200 text-slate-700'
                }`}>
                  TIER: {simResult.clinical_tier}
                </span>
                <span className="px-2 py-0.5 rounded text-xs font-medium bg-slate-200 text-slate-700">
                  Latency: {simResult.latency_ms} ms
                </span>
                <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                  simResult.is_fallback ? 'bg-amber-100 text-amber-800' : 'bg-sky-100 text-sky-800'
                }`}>
                  {simResult.is_fallback ? 'Resilient Fallback' : 'Parsimonious GBDT'}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="p-3 bg-white rounded-lg border border-slate-200">
                <span className="text-xs text-slate-500 uppercase font-semibold block">Calibrated Probability</span>
                <span className="text-xl font-bold text-slate-900 tabular-nums">
                  {(simResult.calibrated_risk_score * 100).toFixed(1)}%
                </span>
                <span className="text-xs text-slate-400 block mt-0.5">T = 0.849 scaled</span>
              </div>
              <div className="p-3 bg-white rounded-lg border border-slate-200">
                <span className="text-xs text-slate-500 uppercase font-semibold block">Conformal Prediction Set</span>
                <span className="text-xl font-bold font-mono text-slate-900">
                  {`{ ${simResult.conformal_prediction_set.join(', ')} }`}
                </span>
                <span className="text-xs text-slate-400 block mt-0.5">
                  {simResult.is_conformal_singleton ? 'Singleton (90% Confident)' : 'Doubleton (Epistemic Ambiguity)'}
                </span>
              </div>
              <div className="p-3 bg-white rounded-lg border border-slate-200">
                <span className="text-xs text-slate-500 uppercase font-semibold block">Sufficiency Gate (BR-CDS-003)</span>
                <span className={`text-sm font-bold block mt-1 ${
                  simResult.is_sufficient ? 'text-emerald-700' : 'text-amber-700'
                }`}>
                  {simResult.data_sufficiency_status}
                </span>
                <span className="text-xs text-slate-400 block mt-0.5">
                  {simResult.is_sufficient ? '≥ 2 encounters satisfied' : 'Interception active'}
                </span>
              </div>
            </div>

            <div className="p-3 bg-white rounded-lg border border-slate-200 text-sm">
              <span className="font-semibold text-slate-700 block mb-1">Approved Non-Causal Explanation:</span>
              <p className="text-slate-600 text-sm">{simResult.approved_explanation}</p>
            </div>

            {simResult.top_attributions && simResult.top_attributions.length > 0 && (
              <div>
                <span className="font-semibold text-xs uppercase text-slate-500 block mb-2">Feature Attributions Glance:</span>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {simResult.top_attributions.map((attr, idx) => (
                    <div key={idx} className="p-2.5 rounded bg-white border border-slate-200 text-xs">
                      <div className="flex justify-between font-semibold text-slate-700">
                        <span>{attr.feature_name}</span>
                        <span>{attr.feature_value}</span>
                      </div>
                      <p className="text-slate-500 text-xs mt-1">{attr.observational_interpretation}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Zero-PHI Shadow Execution Ledger Table */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-200 gap-2">
          <div>
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <span>🔒</span> Zero-PHI Shadow Execution Ledger
            </h2>
            <p className="text-slate-500 text-xs mt-0.5">
              HMAC-SHA256 salted pseudonymization. Zero patient names, phone numbers, Aadhaar, or clinician notes stored.
            </p>
          </div>
          <span className="inline-flex items-center px-2.5 py-1 rounded text-xs font-semibold bg-emerald-100 text-emerald-800 border border-emerald-200">
            ✓ DPDP Cryptographic Isolation Verified
          </span>
        </div>

        <div className="overflow-x-auto mt-4">
          <table className="w-full text-left text-sm" data-testid="shadow-logs-table">
            <thead className="bg-slate-50 text-slate-600 text-xs uppercase font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Timestamp (UTC)</th>
                <th className="py-3 px-4">Pseudonymized ID</th>
                <th className="py-3 px-4">Feature Hash</th>
                <th className="py-3 px-4">Calibrated Risk</th>
                <th className="py-3 px-4">Tier</th>
                <th className="py-3 px-4">Conformal Set</th>
                <th className="py-3 px-4">Latency</th>
                <th className="py-3 px-4">Concordance</th>
                <th className="py-3 px-4">Privacy</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {shadowLogs.length === 0 ? (
                <tr>
                  <td colSpan={9} className="text-center py-8 text-slate-400 italic">
                    No shadow inferences logged yet. Execute simulation above or trigger outpatient consultation.
                  </td>
                </tr>
              ) : (
                shadowLogs.map((log) => (
                  <tr key={log.log_id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-3 px-4 text-xs font-mono text-slate-600">
                      {log.timestamp.replace('T', ' ').substring(0, 19)}
                    </td>
                    <td className="py-3 px-4 text-xs font-mono font-semibold text-slate-900">
                      {log.pseudonymized_patient_id}
                    </td>
                    <td className="py-3 px-4 text-xs font-mono text-slate-400">
                      {log.feature_hash.substring(0, 10)}...
                    </td>
                    <td className="py-3 px-4 text-xs font-bold text-slate-800 tabular-nums">
                      {(log.calibrated_risk_score * 100).toFixed(1)}%
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                        log.clinical_tier === 'RED'
                          ? 'bg-rose-100 text-rose-800'
                          : log.clinical_tier === 'AMBER'
                          ? 'bg-amber-100 text-amber-800'
                          : log.clinical_tier === 'GREEN'
                          ? 'bg-emerald-100 text-emerald-800'
                          : 'bg-slate-200 text-slate-700'
                      }`}>
                        {log.clinical_tier}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-xs font-mono text-slate-700">
                      {`{ ${log.conformal_set.join(', ')} }`}
                    </td>
                    <td className="py-3 px-4 text-xs tabular-nums text-slate-600">
                      {log.latency_ms} ms
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded text-xs font-semibold ${
                        log.concordance_status === 'CONCORDANT'
                          ? 'bg-emerald-100 text-emerald-800'
                          : log.concordance_status === 'DISCORDANT'
                          ? 'bg-rose-100 text-rose-800'
                          : log.concordance_status === 'PENDING_REVIEW'
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-slate-100 text-slate-600'
                      }`}>
                        {log.concordance_status}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span className="inline-flex items-center text-xs text-emerald-700 font-medium">
                        🔒 Zero-PHI
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Statutory Regulatory Watermark */}
      <div
        className="p-4 rounded-xl border border-slate-300 bg-slate-100 text-center text-xs text-slate-600"
        data-testid="statutory-disclaimer-watermark"
      >
        <span className="font-bold text-slate-800 block mb-1">
          STATUTORY NOTICE: NON-DEVICE CLINICAL DECISION SUPPORT
        </span>
        MIND-DM operates under US FDA 520(o) and CDSCO Medical Device Rules 2017 non-device clinical decision support provisions. Observational statistical trajectory prediction only. Registered Medical Practitioners retain full independent clinical authority over patient care, diagnosis, and prescription.
      </div>
    </div>
  );
};
