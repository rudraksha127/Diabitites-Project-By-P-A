import React, { useState } from 'react';
import { apiClient } from '../../api/client';
import {
  ActivePrescriptionView,
  AdherenceStatus,
  PatientAdherenceLogCreate,
  PatientAdherenceLogResponse,
} from '../../api/types';

interface MedicationAdherenceCardProps {
  patientId: string;
  prescriptions: ActivePrescriptionView[];
  onAdherenceLogged: (log: PatientAdherenceLogResponse) => void;
}

const CAUSAL_REGEX = /\b(caused|causing|because|due to|led to|leads to)\b/i;

export const MedicationAdherenceCard: React.FC<MedicationAdherenceCardProps> = ({
  patientId,
  prescriptions,
  onAdherenceLogged,
}) => {
  const [selectedMed, setSelectedMed] = useState<string>(
    prescriptions.length > 0 ? prescriptions[0].medication_name : ''
  );
  const [adherenceStatus, setAdherenceStatus] = useState<AdherenceStatus>('TAKEN_AS_PRESCRIBED');
  const [reasonIfMissed, setReasonIfMissed] = useState<string>('');
  const [sideEffects, setSideEffects] = useState<string>('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const hasCausalViolation =
    (reasonIfMissed && CAUSAL_REGEX.test(reasonIfMissed)) ||
    (sideEffects && CAUSAL_REGEX.test(sideEffects));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    if (!selectedMed) {
      setError('Please select a medication from your prescribed regimen.');
      return;
    }

    if (hasCausalViolation) {
      setError("Please avoid causal words like 'caused', 'because', or 'due to' in your comments.");
      return;
    }

    const payload: PatientAdherenceLogCreate = {
      patient_id: patientId,
      medication_name: selectedMed,
      adherence_status: adherenceStatus,
      actual_taken_time:
        adherenceStatus === 'TAKEN_AS_PRESCRIBED' || adherenceStatus === 'MODIFIED_DOSE'
          ? new Date().toISOString()
          : null,
      reason_if_missed: reasonIfMissed.trim() || null,
      side_effects_reported: sideEffects.trim() || null,
    };

    setLoading(true);
    try {
      const res = await apiClient.recordPortalAdherence(payload);
      setSuccess(`Adherence logged for ${selectedMed}.`);
      setReasonIfMissed('');
      setSideEffects('');
      onAdherenceLogged(res);
    } catch (err: any) {
      setError(err.message || 'Failed to record adherence.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      data-testid="patient-adherence-card"
      className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden"
    >
      <div className="bg-emerald-50 px-5 py-3 border-b border-emerald-100 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-xl">💊</span>
          <div>
            <h3 className="text-sm font-semibold text-emerald-950">Medication Intake & Adherence</h3>
            <p className="text-xs text-emerald-700">Track daily pills, missed doses, or side effects</p>
          </div>
        </div>
        <span
          data-testid="adherence-tier-badge"
          className="text-2xs font-semibold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 border border-emerald-200"
        >
          TIER 4 (SELF-REPORT)
        </span>
      </div>

      <div className="p-5 space-y-4">
        {/* Active Prescriptions list */}
        <div>
          <h4 className="text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">
            Your Active Doctor Prescriptions
          </h4>
          <div className="space-y-2">
            {prescriptions.map((p, idx) => (
              <div
                key={idx}
                className="p-3 bg-slate-50 border border-slate-200 rounded-lg flex items-center justify-between"
              >
                <div>
                  <div className="text-xs font-bold text-slate-900">{p.medication_name}</div>
                  <div className="text-2xs text-slate-500">
                    {p.dosage} • {p.frequency} • {p.route} • {p.instructions || 'With meals'}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => setSelectedMed(p.medication_name)}
                  className={`text-2xs px-2.5 py-1 rounded font-medium transition-colors ${
                    selectedMed === p.medication_name
                      ? 'bg-emerald-600 text-white'
                      : 'bg-white border border-slate-300 text-slate-700 hover:bg-slate-100'
                  }`}
                >
                  {selectedMed === p.medication_name ? 'Selected' : 'Log Intake'}
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Adherence Logging Form */}
        <form onSubmit={handleSubmit} className="pt-3 border-t border-slate-100 space-y-3">
          {error && (
            <div className="p-2.5 bg-rose-50 border border-rose-200 rounded text-xs text-rose-800">
              {error}
            </div>
          )}
          {success && (
            <div className="p-2.5 bg-emerald-50 border border-emerald-200 rounded text-xs text-emerald-800">
              ✓ {success}
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Medication to Log</label>
            <input
              type="text"
              readOnly
              value={selectedMed}
              data-testid="adherence-selected-med-display"
              className="w-full text-xs px-3 py-2 bg-slate-100 border border-slate-300 rounded font-medium text-slate-800"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Intake Status</label>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              {[
                { id: 'TAKEN_AS_PRESCRIBED', label: '✓ Taken as Prescribed' },
                { id: 'MISSED_DOSE', label: '✗ Missed Dose' },
                { id: 'MODIFIED_DOSE', label: '½ Modified Dose' },
                { id: 'SIDE_EFFECT_SKIPPED', label: '⚠ Skipped: Side Effect' },
              ].map((s) => (
                <button
                  key={s.id}
                  type="button"
                  data-testid={`adherence-status-${s.id}`}
                  onClick={() => setAdherenceStatus(s.id as AdherenceStatus)}
                  className={`py-2 px-2 text-2xs font-semibold rounded-lg border text-center transition-all ${
                    adherenceStatus === s.id
                      ? 'bg-emerald-600 text-white border-emerald-600 shadow-sm'
                      : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50'
                  }`}
                >
                  {s.label}
                </button>
              ))}
            </div>
          </div>

          {adherenceStatus !== 'TAKEN_AS_PRESCRIBED' && (
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Reason for Skipping / Changing Dose
              </label>
              <input
                type="text"
                placeholder="e.g. Traveling and forgot pills, ran out of stock, feeling nauseous..."
                value={reasonIfMissed}
                onChange={(e) => setReasonIfMissed(e.target.value)}
                data-testid="adherence-reason-input"
                className="w-full text-xs px-3 py-2 bg-white border border-slate-300 rounded focus:ring-2 focus:ring-emerald-500 focus:outline-none"
              />
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Any Side Effects or Discomfort? (Optional)
            </label>
            <input
              type="text"
              placeholder="e.g. Mild stomach upset, metallic taste..."
              value={sideEffects}
              onChange={(e) => setSideEffects(e.target.value)}
              data-testid="adherence-side-effects-input"
              className="w-full text-xs px-3 py-2 bg-white border border-slate-300 rounded focus:ring-2 focus:ring-emerald-500 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={loading || hasCausalViolation || !selectedMed}
            data-testid="portal-submit-adherence-btn"
            className="w-full py-2.5 px-4 bg-emerald-600 hover:bg-emerald-700 disabled:bg-slate-300 text-white font-medium text-xs rounded-lg transition-colors shadow-sm"
          >
            {loading ? 'Recording Log...' : 'Confirm Medication Intake Log'}
          </button>
        </form>
      </div>
    </div>
  );
};
