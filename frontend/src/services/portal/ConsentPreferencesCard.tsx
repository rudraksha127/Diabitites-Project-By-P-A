import React, { useState } from 'react';
import { apiClient } from '../../api/client';
import { DpdpConsentPreferences, UpdateConsentRequest } from '../../api/types';

interface ConsentPreferencesCardProps {
  patientId: string;
  initialConsent: DpdpConsentPreferences;
  onConsentUpdated: (updated: DpdpConsentPreferences) => void;
}

export const ConsentPreferencesCard: React.FC<ConsentPreferencesCardProps> = ({
  patientId,
  initialConsent,
  onConsentUpdated,
}) => {
  const [purposeB, setPurposeB] = useState<boolean>(initialConsent.purpose_b_testing_reminders);
  const [purposeC, setPurposeC] = useState<boolean>(initialConsent.purpose_c_research_anonymized);
  const [caregiverAllowed, setCaregiverAllowed] = useState<boolean>(
    initialConsent.caregiver_access_permitted
  );
  const [caregiverName, setCaregiverName] = useState<string>(initialConsent.caregiver_name || '');
  const [caregiverPhone, setCaregiverPhone] = useState<string>('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    const payload: UpdateConsentRequest = {
      purpose_b_testing_reminders: purposeB,
      purpose_c_research_anonymized: purposeC,
      caregiver_access_permitted: caregiverAllowed,
      caregiver_name: caregiverAllowed ? caregiverName.trim() : null,
      caregiver_phone_e164: caregiverAllowed && caregiverPhone ? caregiverPhone.trim() : null,
    };

    setLoading(true);
    try {
      const res = await apiClient.updatePortalConsent(payload, patientId);
      setSuccess('Your DPDP Act 2023 privacy preferences have been updated.');
      onConsentUpdated(res);
    } catch (err: any) {
      setError(err.message || 'Failed to update consent preferences.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      data-testid="patient-consent-card"
      className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden"
    >
      <div className="bg-purple-50 px-5 py-3 border-b border-purple-100 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-xl">🔒</span>
          <div>
            <h3 className="text-sm font-semibold text-purple-950">DPDP Act 2023 Consent & Privacy</h3>
            <p className="text-xs text-purple-700">Control how your diabetes records are used</p>
          </div>
        </div>
        <span
          data-testid="dpdp-compliance-badge"
          className="text-2xs font-semibold px-2 py-0.5 rounded bg-purple-100 text-purple-800 border border-purple-200"
        >
          DPDP ACT 2023
        </span>
      </div>

      <form onSubmit={handleSubmit} className="p-5 space-y-4 text-xs">
        {error && (
          <div className="p-2.5 bg-rose-50 border border-rose-200 rounded text-rose-800">{error}</div>
        )}
        {success && (
          <div className="p-2.5 bg-emerald-50 border border-emerald-200 rounded text-emerald-800">
            ✓ {success}
          </div>
        )}

        {/* Purpose A: Mandatory Clinical Care */}
        <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg flex items-start gap-3">
          <input
            type="checkbox"
            checked={true}
            disabled={true}
            className="mt-0.5 h-4 w-4 rounded text-purple-600 cursor-not-allowed"
          />
          <div>
            <div className="font-semibold text-slate-900 flex items-center gap-1.5">
              Purpose A: Direct Outpatient Clinical Care
              <span className="text-2xs px-1.5 py-0.2 bg-slate-200 text-slate-700 rounded font-bold">
                MANDATORY
              </span>
            </div>
            <p className="text-2xs text-slate-500 mt-0.5">
              Required by your Registered Medical Practitioner (RMP) to maintain longitudinal health
              timelines and prescribe medications under NMC Regulations.
            </p>
          </div>
        </div>

        {/* Purpose B: Appointment & Testing Reminders */}
        <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg flex items-start gap-3">
          <input
            type="checkbox"
            id="purpose-b-check"
            checked={purposeB}
            onChange={(e) => setPurposeB(e.target.checked)}
            data-testid="portal-consent-purpose-b"
            className="mt-0.5 h-4 w-4 rounded text-purple-600 focus:ring-purple-500"
          />
          <label htmlFor="purpose-b-check" className="cursor-pointer">
            <div className="font-semibold text-slate-900">
              Purpose B: Automated Care Reminders (WhatsApp / SMS)
            </div>
            <p className="text-2xs text-slate-500 mt-0.5">
              Receive quarterly HbA1c testing alerts, prescription refill notices, and upcoming clinic visit reminders.
            </p>
          </label>
        </div>

        {/* Purpose C: Anonymized Research */}
        <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg flex items-start gap-3">
          <input
            type="checkbox"
            id="purpose-c-check"
            checked={purposeC}
            onChange={(e) => setPurposeC(e.target.checked)}
            data-testid="portal-consent-purpose-c"
            className="mt-0.5 h-4 w-4 rounded text-purple-600 focus:ring-purple-500"
          />
          <label htmlFor="purpose-c-check" className="cursor-pointer">
            <div className="font-semibold text-slate-900">
              Purpose C: De-Identified Indian Diabetes Research
            </div>
            <p className="text-2xs text-slate-500 mt-0.5">
              Contribute strictly anonymized glycemic trends to Indian medical research to improve diabetes outcomes.
              Your name, phone, and identifiers are completely stripped.
            </p>
          </label>
        </div>

        {/* Caregiver Access */}
        <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg space-y-3">
          <div className="flex items-start gap-3">
            <input
              type="checkbox"
              id="caregiver-check"
              checked={caregiverAllowed}
              onChange={(e) => setCaregiverAllowed(e.target.checked)}
              data-testid="portal-consent-caregiver"
              className="mt-0.5 h-4 w-4 rounded text-purple-600 focus:ring-purple-500"
            />
            <label htmlFor="caregiver-check" className="cursor-pointer">
              <div className="font-semibold text-slate-900">
                Designated Family Caregiver Viewing Access
              </div>
              <p className="text-2xs text-slate-500 mt-0.5">
                Authorize a family member (spouse, adult child) to view your lab reports and medication schedule.
              </p>
            </label>
          </div>

          {caregiverAllowed && (
            <div className="pl-7 grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2 border-t border-slate-200">
              <div>
                <label className="block text-2xs font-semibold text-slate-700 mb-1">Caregiver Full Name</label>
                <input
                  type="text"
                  placeholder="e.g. Suman Sen (Daughter)"
                  value={caregiverName}
                  onChange={(e) => setCaregiverName(e.target.value)}
                  data-testid="portal-caregiver-name-input"
                  className="w-full text-xs px-2.5 py-1.5 bg-white border border-slate-300 rounded focus:ring-2 focus:ring-purple-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-2xs font-semibold text-slate-700 mb-1">Caregiver Mobile Number</label>
                <input
                  type="tel"
                  placeholder="+91 98112 23344"
                  value={caregiverPhone}
                  onChange={(e) => setCaregiverPhone(e.target.value)}
                  data-testid="portal-caregiver-phone-input"
                  className="w-full text-xs px-2.5 py-1.5 bg-white border border-slate-300 rounded focus:ring-2 focus:ring-purple-500 focus:outline-none"
                />
              </div>
            </div>
          )}
        </div>

        <button
          type="submit"
          disabled={loading}
          data-testid="portal-submit-consent-btn"
          className="w-full py-2.5 px-4 bg-purple-700 hover:bg-purple-800 disabled:bg-slate-300 text-white font-medium text-xs rounded-lg transition-colors shadow-sm"
        >
          {loading ? 'Saving Preferences...' : 'Save Privacy & Consent Preferences'}
        </button>

        <p className="text-2xs text-slate-400 text-center">
          Notice: Under Section 6 of India's Digital Personal Data Protection Act 2023, you have the right to withdraw
          or alter your consent preferences at any time.
        </p>
      </form>
    </div>
  );
};
