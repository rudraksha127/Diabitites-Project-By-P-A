import React, { useState, useEffect } from 'react';
import { apiClient } from '../../api/client';
import {
  AbdmStatusResponse,
  AbhaVerificationResponse,
  FhirBundle,
  FhirValidationResponse,
  HipDiscoveryResponse,
} from '../../api/types';

export const AbdmFhirConsole: React.FC = () => {
  const [abdmStatus, setAbdmStatus] = useState<AbdmStatusResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // ABHA Verification State (Milestone 1)
  const [abhaInput, setAbhaInput] = useState('91-1234-5678-9012');
  const [abhaResult, setAbhaResult] = useState<AbhaVerificationResponse | null>(null);
  const [abhaLoading, setAbhaLoading] = useState(false);

  // HIP Discovery State (Milestone 2)
  const [hipPhone, setHipPhone] = useState('+919876543210');
  const [hipResult, setHipResult] = useState<HipDiscoveryResponse | null>(null);
  const [hipLoading, setHipLoading] = useState(false);

  // FHIR Bundle Export & Validation State
  const [patientIdInput, setPatientIdInput] = useState('pat-001');
  const [bundleResult, setBundleResult] = useState<FhirBundle | null>(null);
  const [validationResult, setValidationResult] = useState<FhirValidationResponse | null>(null);
  const [bundleLoading, setBundleLoading] = useState(false);

  // Tab State
  const [activeTab, setActiveTab] = useState<'bundle' | 'm1' | 'm2' | 'terminology'>('bundle');

  const loadStatus = async () => {
    try {
      setLoading(true);
      setError(null);
      const status = await apiClient.getAbdmStatus();
      setAbdmStatus(status);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch ABDM status.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadStatus();
  }, []);

  const handleVerifyAbha = async () => {
    try {
      setAbhaLoading(true);
      setError(null);
      const res = await apiClient.verifyAbha({ abha_id: abhaInput });
      setAbhaResult(res);
    } catch (err: any) {
      setError(err.message || 'ABHA verification failed.');
    } finally {
      setAbhaLoading(false);
    }
  };

  const handleDiscoverHip = async () => {
    try {
      setHipLoading(true);
      setError(null);
      const res = await apiClient.discoverHipPatient({
        patient_phone: hipPhone,
        gender: 'M',
        year_of_birth: 1968,
      });
      setHipResult(res);
    } catch (err: any) {
      setError(err.message || 'HIP Patient discovery failed.');
    } finally {
      setHipLoading(false);
    }
  };

  const handleGenerateBundle = async () => {
    try {
      setBundleLoading(true);
      setError(null);
      setValidationResult(null);
      const bundle = await apiClient.exportPatientFhirBundle(patientIdInput);
      setBundleResult(bundle);

      // Automatically validate the bundle against NRCeS DocumentBundle profile
      const val = await apiClient.validateFhirResource({ resource: bundle });
      setValidationResult(val);
    } catch (err: any) {
      setError(err.message || 'Failed to generate NRCeS FHIR Bundle.');
    } finally {
      setBundleLoading(false);
    }
  };

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Title & Statutory Non-Certification Gate Notice */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b pb-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <span role="img" aria-label="globe">🌐</span> NRCeS FHIR R4 & ABDM Interoperability
          </h1>
          <p className="text-sm text-gray-600 mt-1">
            NRCeS NDHM Implementation Guide Profile Mapper & ABDM Milestones M1, M2 (HIP), and M3 (HIU) Bridge.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="px-3 py-1 bg-blue-100 text-blue-800 text-xs font-semibold rounded-full border border-blue-200">
            NRCeS FHIR R4 v0.1.0
          </span>
          <span className="px-3 py-1 bg-amber-100 text-amber-900 text-xs font-semibold rounded-full border border-amber-300">
            Conformant (Mapping Ready)
          </span>
          <span className="px-3 py-1 bg-emerald-100 text-emerald-800 text-xs font-semibold rounded-full border border-emerald-300">
            Sovereign Indian Cloud (Zoho)
          </span>
        </div>
      </div>

      {loading && (
        <div className="text-center py-2 text-xs text-indigo-600 animate-pulse bg-indigo-50 rounded border border-indigo-100">
          Fetching NRCeS NDHM Implementation Guide & ABDM Gateway Milestone status...
        </div>
      )}

      {/* Statutory Acceptance Gate Disclaimer Card */}
      <div className="bg-amber-50 border-l-4 border-amber-500 p-4 rounded-r-md shadow-sm">
        <div className="flex items-start">
          <div className="flex-shrink-0 text-amber-600 font-bold text-lg mr-3">⚠️</div>
          <div>
            <h3 className="text-sm font-bold text-amber-900">
              Statutory Acceptance Gate (INV-ABDM-CERT): Non-Certification Assertion
            </h3>
            <p className="text-xs text-amber-800 mt-1 leading-relaxed">
              {abdmStatus?.statutory_gate_notice ||
                'Mappings and conformance tests verified against NRCeS schemas. Official ABDM Stage 1-3 certification requires formal NHA Sandbox Bridge testing and clinical partner MOU. Never claim ABDM certification from a mapping-only test.'}
            </p>
            <div className="mt-2 flex items-center gap-4 text-xs font-medium text-amber-900">
              <span>Official NHA Certified: <strong className="text-red-700">NO (Mapping & Conformance Ready)</strong></span>
              <span>•</span>
              <span>Data Sovereignty: <strong>Zoho Cloud (Chennai & Mumbai Data Centers)</strong></span>
              <span>•</span>
              <span>Edge Delivery: <strong>Cloudflare Edge CDN (Zero AWS Footprint)</strong></span>
            </div>
          </div>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-300 text-red-800 p-4 rounded-md text-sm">
          <strong>Error:</strong> {error}
        </div>
      )}

      {/* ABDM Milestones Readiness Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white border rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-500">Milestone 1</span>
            <span className="px-2 py-0.5 bg-green-100 text-green-800 text-xs font-bold rounded">Simulated</span>
          </div>
          <h4 className="text-sm font-bold text-gray-900">M1: ABHA Authentication</h4>
          <p className="text-xs text-gray-600 mt-1">
            Verification and KYC resolution for 14-digit ABHA numbers and username@abdm handles.
          </p>
        </div>

        <div className="bg-white border rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-500">Milestone 2</span>
            <span className="px-2 py-0.5 bg-green-100 text-green-800 text-xs font-bold rounded">Simulated</span>
          </div>
          <h4 className="text-sm font-bold text-gray-900">M2: HIP Data Transfer</h4>
          <p className="text-xs text-gray-600 mt-1">
            Health Information Provider discovery, care context resolution, and NRCeS document bundle linking.
          </p>
        </div>

        <div className="bg-white border rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-500">Milestone 3</span>
            <span className="px-2 py-0.5 bg-indigo-100 text-indigo-800 text-xs font-bold rounded">Conformant</span>
          </div>
          <h4 className="text-sm font-bold text-gray-900">M3: HIU Data Exchange</h4>
          <p className="text-xs text-gray-600 mt-1">
            Health Information User consent-gated longitudinal intake with 4-tier decoupled timestamps.
          </p>
        </div>
      </div>

      {/* Interactive Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8" aria-label="Tabs">
          <button
            onClick={() => setActiveTab('bundle')}
            className={`py-3 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'bundle'
                ? 'border-indigo-600 text-indigo-600 font-bold'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            📋 FHIR R4 Bundle Explorer & Validator
          </button>
          <button
            onClick={() => setActiveTab('m1')}
            className={`py-3 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'm1'
                ? 'border-indigo-600 text-indigo-600 font-bold'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            🆔 ABHA Verification (M1)
          </button>
          <button
            onClick={() => setActiveTab('m2')}
            className={`py-3 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'm2'
                ? 'border-indigo-600 text-indigo-600 font-bold'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            🏥 HIP Discovery (M2)
          </button>
          <button
            onClick={() => setActiveTab('terminology')}
            className={`py-3 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'terminology'
                ? 'border-indigo-600 text-indigo-600 font-bold'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            📖 Terminology Matrix (LOINC & RxNorm)
          </button>
        </nav>
      </div>

      {/* TAB 1: FHIR Bundle Explorer & Validator */}
      {activeTab === 'bundle' && (
        <div className="bg-white border rounded-lg p-6 shadow-sm space-y-6">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
            <div className="flex-1 max-w-md">
              <label className="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1">
                MIND-DM Patient Identifier
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={patientIdInput}
                  onChange={(e) => setPatientIdInput(e.target.value)}
                  placeholder="e.g. pat-001"
                  className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
                />
                <button
                  onClick={handleGenerateBundle}
                  disabled={bundleLoading}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium px-4 py-2 rounded-md text-sm shadow transition disabled:opacity-50"
                >
                  {bundleLoading ? 'Generating...' : 'Export & Validate'}
                </button>
              </div>
            </div>

            {validationResult && (
              <div className={`p-3 rounded-md border text-xs ${
                validationResult.is_valid
                  ? 'bg-emerald-50 border-emerald-300 text-emerald-800'
                  : 'bg-red-50 border-red-300 text-red-800'
              }`}>
                <div className="font-bold flex items-center gap-1">
                  <span>{validationResult.is_valid ? '✅ Conformance Passed' : '❌ Validation Failed'}</span>
                </div>
                <div className="mt-1">
                  Profile: <code className="font-mono">{validationResult.profile_checked}</code>
                </div>
                {validationResult.issues_detected.length > 0 && (
                  <ul className="list-disc list-inside mt-1">
                    {validationResult.issues_detected.map((iss, i) => (
                      <li key={i}>{iss}</li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>

          {/* Bundle Summary & Invariants */}
          <div className="bg-slate-50 border rounded-md p-4 text-xs text-slate-700 space-y-2">
            <div className="font-bold text-slate-900">Enforced Interoperability Invariants:</div>
            <ul className="grid grid-cols-1 md:grid-cols-2 gap-2 list-disc list-inside">
              <li>
                <strong>is_inferred_ingestion = False:</strong> Preserves 5-tier medication semantics in FHIR extensions.
              </li>
              <li>
                <strong>4-Tier Decoupled Timestamps:</strong> effectiveDateTime (draw) ≠ issued (lab signoff) ≠ recorded (server arrival).
              </li>
              <li>
                <strong>Authoritative Coding:</strong> LOINC for lab vitals, RxNorm + SNOMED CT for antidiabetic medications.
              </li>
              <li>
                <strong>Cryptographic Provenance:</strong> SHA-256 digest embedded in FHIR Provenance resource with RMP signoff.
              </li>
            </ul>
          </div>

          {/* Syntax-Highlighted FHIR JSON Viewer */}
          {bundleResult ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-gray-500 uppercase">
                  NRCeS Document Bundle ({bundleResult.entry?.length || 0} Entries)
                </span>
                <button
                  onClick={() => {
                    const blob = new Blob([JSON.stringify(bundleResult, null, 2)], { type: 'application/json' });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `fhir_bundle_${patientIdInput}.json`;
                    a.click();
                  }}
                  className="text-xs text-indigo-600 hover:text-indigo-800 font-medium"
                >
                  ⬇️ Download FHIR JSON
                </button>
              </div>
              <pre className="bg-gray-900 text-gray-100 p-4 rounded-md text-xs font-mono overflow-auto max-h-96 border">
                {JSON.stringify(bundleResult, null, 2)}
              </pre>
            </div>
          ) : (
            <div className="text-center py-12 text-sm text-gray-500 bg-gray-50 rounded-md border border-dashed">
              Click &quot;Export & Validate&quot; to fetch and inspect the NRCeS FHIR R4 Document Bundle.
            </div>
          )}
        </div>
      )}

      {/* TAB 2: ABHA Verification Simulator (M1) */}
      {activeTab === 'm1' && (
        <div className="bg-white border rounded-lg p-6 shadow-sm space-y-6">
          <div className="max-w-md space-y-4">
            <div>
              <label className="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1">
                ABHA Number or ABHA Address
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={abhaInput}
                  onChange={(e) => setAbhaInput(e.target.value)}
                  placeholder="e.g. 91-1234-5678-9012 or patient@abdm"
                  className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
                />
                <button
                  onClick={handleVerifyAbha}
                  disabled={abhaLoading}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium px-4 py-2 rounded-md text-sm shadow transition disabled:opacity-50"
                >
                  {abhaLoading ? 'Verifying...' : 'Verify ABHA'}
                </button>
              </div>
              <p className="text-xs text-gray-500 mt-1">
                Format: 14-digit number (e.g. 91-1234-5678-9012) or username@abdm.
              </p>
            </div>
          </div>

          {abhaResult && (
            <div className="border rounded-md p-4 bg-gray-50 space-y-3">
              <div className="flex items-center justify-between border-b pb-2">
                <span className="font-bold text-sm text-gray-900">ABHA Sandbox Verification Result</span>
                <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                  abhaResult.is_valid_format
                    ? 'bg-green-100 text-green-800 border border-green-300'
                    : 'bg-red-100 text-red-800 border border-red-300'
                }`}>
                  {abhaResult.verification_status}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div>
                  <span className="text-gray-500">ABHA Number:</span>
                  <div className="font-semibold text-gray-800">{abhaResult.abha_number || 'N/A'}</div>
                </div>
                <div>
                  <span className="text-gray-500">ABHA Address:</span>
                  <div className="font-semibold text-gray-800">{abhaResult.abha_address || 'N/A'}</div>
                </div>
                <div>
                  <span className="text-gray-500">KYC Status:</span>
                  <div className="font-semibold text-gray-800">{abhaResult.kyc_status}</div>
                </div>
                <div>
                  <span className="text-gray-500">Authentication Methods:</span>
                  <div className="font-semibold text-gray-800">
                    {abhaResult.auth_methods?.join(', ') || 'None'}
                  </div>
                </div>
              </div>
              <div className="text-xs text-gray-600 border-t pt-2">
                {abhaResult.message}
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: HIP Discovery Simulator (M2) */}
      {activeTab === 'm2' && (
        <div className="bg-white border rounded-lg p-6 shadow-sm space-y-6">
          <div className="max-w-md space-y-4">
            <div>
              <label className="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1">
                Patient Mobile Number (E.164)
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={hipPhone}
                  onChange={(e) => setHipPhone(e.target.value)}
                  placeholder="+919876543210"
                  className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
                />
                <button
                  onClick={handleDiscoverHip}
                  disabled={hipLoading}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium px-4 py-2 rounded-md text-sm shadow transition disabled:opacity-50"
                >
                  {hipLoading ? 'Discovering...' : 'Discover in HIP'}
                </button>
              </div>
            </div>
          </div>

          {hipResult && (
            <div className="border rounded-md p-4 bg-gray-50 space-y-3">
              <div className="flex items-center justify-between border-b pb-2">
                <span className="font-bold text-sm text-gray-900">ABDM M2 Patient Discovery Result</span>
                <span className="px-2 py-0.5 rounded text-xs font-bold bg-green-100 text-green-800 border border-green-300">
                  {hipResult.matched ? 'MATCHED' : 'UNMATCHED'}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div>
                  <span className="text-gray-500">Matched Patient Name:</span>
                  <div className="font-semibold text-gray-800">{hipResult.display_name}</div>
                </div>
                <div>
                  <span className="text-gray-500">Patient Identifier:</span>
                  <div className="font-semibold text-gray-800">{hipResult.patient_reference}</div>
                </div>
              </div>

              <div className="border-t pt-3">
                <span className="text-xs font-bold text-gray-700 block mb-2">
                  Linked Care Contexts ({hipResult.care_contexts?.length || 0})
                </span>
                <div className="space-y-2">
                  {hipResult.care_contexts?.map((cc, i) => (
                    <div key={i} className="bg-white border rounded p-2 text-xs flex justify-between items-center">
                      <div>
                        <div className="font-bold text-gray-800">{cc.display}</div>
                        <div className="text-gray-500 font-mono">{cc.care_context_reference}</div>
                      </div>
                      <span className="px-2 py-0.5 bg-blue-50 text-blue-700 border border-blue-200 rounded text-xs">
                        HIP Context
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 4: Authoritative Terminology Mapping Matrix */}
      {activeTab === 'terminology' && (
        <div className="bg-white border rounded-lg p-6 shadow-sm space-y-6">
          <div>
            <h3 className="text-sm font-bold text-gray-900">Laboratory & Vital Signs (LOINC Standard)</h3>
            <p className="text-xs text-gray-500 mt-1">Authoritative LOINC concepts aligned with NRCeS NDHM profiles.</p>
            <div className="mt-3 overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200 text-xs">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">Observation</th>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">LOINC Code</th>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">Standard Display</th>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">UCUM Unit</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Hemoglobin A1c (HbA1c)</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">4548-4</td>
                    <td className="px-3 py-2 text-gray-700">Hemoglobin A1c/Hemoglobin.total in Blood</td>
                    <td className="px-3 py-2 font-mono text-gray-600">%</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Fasting Blood Sugar (FBS)</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">1558-6</td>
                    <td className="px-3 py-2 text-gray-700">Fasting glucose [Mass/volume] in Blood</td>
                    <td className="px-3 py-2 font-mono text-gray-600">mg/dL</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Postprandial Blood Sugar (PPBS)</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">2839-9</td>
                    <td className="px-3 py-2 text-gray-700">Postprandial glucose [Mass/volume] in Blood</td>
                    <td className="px-3 py-2 font-mono text-gray-600">mg/dL</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Random Blood Sugar (RBS)</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">2339-0</td>
                    <td className="px-3 py-2 text-gray-700">Glucose [Mass/volume] in Blood</td>
                    <td className="px-3 py-2 font-mono text-gray-600">mg/dL</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Systolic Blood Pressure</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">8480-6</td>
                    <td className="px-3 py-2 text-gray-700">Systolic blood pressure</td>
                    <td className="px-3 py-2 font-mono text-gray-600">mm[Hg]</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Diastolic Blood Pressure</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">8462-4</td>
                    <td className="px-3 py-2 text-gray-700">Diastolic blood pressure</td>
                    <td className="px-3 py-2 font-mono text-gray-600">mm[Hg]</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div className="border-t pt-4">
            <h3 className="text-sm font-bold text-gray-900">Antidiabetic Drug Terminology (RxNorm & SNOMED CT)</h3>
            <p className="text-xs text-gray-500 mt-1">Cross-mapping preserving 5-tier semantics with is_inferred_ingestion = False.</p>
            <div className="mt-3 overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200 text-xs">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">Generic Drug</th>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">RxNorm CUI</th>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">SNOMED CT</th>
                    <th className="px-3 py-2 text-left font-semibold text-gray-600">Evidence Tier Invariant</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Metformin</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">6809</td>
                    <td className="px-3 py-2 font-mono text-gray-700">372567009</td>
                    <td className="px-3 py-2 text-emerald-700 font-semibold">is_inferred_ingestion = false</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Empagliflozin</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">1545653</td>
                    <td className="px-3 py-2 font-mono text-gray-700">703123005</td>
                    <td className="px-3 py-2 text-emerald-700 font-semibold">is_inferred_ingestion = false</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Dapagliflozin</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">1488564</td>
                    <td className="px-3 py-2 font-mono text-gray-700">703121007</td>
                    <td className="px-3 py-2 text-emerald-700 font-semibold">is_inferred_ingestion = false</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Glimepiride</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">25789</td>
                    <td className="px-3 py-2 font-mono text-gray-700">386965005</td>
                    <td className="px-3 py-2 text-emerald-700 font-semibold">is_inferred_ingestion = false</td>
                  </tr>
                  <tr>
                    <td className="px-3 py-2 font-medium text-gray-900">Sitagliptin</td>
                    <td className="px-3 py-2 font-mono text-indigo-600 font-bold">593411</td>
                    <td className="px-3 py-2 font-mono text-gray-700">423406005</td>
                    <td className="px-3 py-2 text-emerald-700 font-semibold">is_inferred_ingestion = false</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Statutory Non-Device Footer Notice */}
      <div className="text-center text-xs text-gray-400 py-4 border-t">
        MIND-DM Interoperability Module • Non-Diagnostic CDS Support • US FDA 520(o) & CDSCO Medical Device Rules 2017
      </div>
    </div>
  );
};
