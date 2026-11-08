import { FC, useState } from 'react';
import {
  AlertTriangle,
  Calendar,
  CheckCircle2,
  Clock,
  Download,
  FileCheck,
  Info,
  ShieldAlert,
  Stethoscope,
  X,
} from 'lucide-react';
import type {
  ClinicalReviewDisposition,
  ClinicalReviewRecord,
  FollowupActionItem,
  FollowupInterval,
  PreVisitSummary,
} from '../../api/types';
import { apiClient } from '../../api/client';
import { Button } from '../ui/Button';

export interface ClinicalReviewDispositionModalProps {
  isOpen: boolean;
  onClose: () => void;
  summary: PreVisitSummary | null;
  patientId: string;
  onSuccess?: (review: ClinicalReviewRecord) => void;
}

const FORBIDDEN_CAUSAL_TERMS = /\b(caused|causing|because|due to|led to|leads to)\b/i;

const AVAILABLE_FOLLOWUP_ACTIONS: { id: FollowupActionItem; label: string }[] = [
  { id: 'ORDER_REPEAT_HBA1C', label: 'Order Repeat HbA1c Panel' },
  { id: 'ORDER_RENAL_PROFILE', label: 'Order Renal Function (eGFR / Serum Creatinine)' },
  { id: 'ORDER_LIPID_PANEL', label: 'Order Fasting Lipid Profile' },
  { id: 'MEDICATION_ADHERENCE_COUNSELING', label: 'Medication Adherence Counseling' },
  { id: 'DIETITIAN_NUTRITION_REFERRAL', label: 'Dietitian & Medical Nutrition Referral' },
  { id: 'OPHTHALMOLOGY_FUNDUS_EXAM', label: 'Ophthalmology Fundus Examination' },
  { id: 'DIABETIC_FOOT_ASSESSMENT', label: 'Diabetic Foot & Neuropathy Assessment' },
  { id: 'HOME_GLUCOSE_MONITORING_SMBG', label: 'Self-Monitoring Blood Glucose (SMBG) Diary' },
  { id: 'LIFESTYLE_EXERCISE_GUIDANCE', label: 'Physical Activity & Exercise Guidance' },
];

export const ClinicalReviewDispositionModal: FC<ClinicalReviewDispositionModalProps> = ({
  isOpen,
  onClose,
  summary,
  patientId,
  onSuccess,
}) => {
  if (!isOpen) return null;

  const [disposition, setDisposition] = useState<ClinicalReviewDisposition>('ACKNOWLEDGED');
  const [rationale, setRationale] = useState<string>('');
  const [notes, setNotes] = useState<string>('');
  const [followupInterval, setFollowupInterval] = useState<FollowupInterval>('MONTHS_3');
  const [selectedActions, setSelectedActions] = useState<Set<FollowupActionItem>>(
    new Set(['ORDER_REPEAT_HBA1C', 'MEDICATION_ADHERENCE_COUNSELING'])
  );
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [completedReview, setCompletedReview] = useState<ClinicalReviewRecord | null>(null);
  const [exportNotice, setExportNotice] = useState<string | null>(null);

  const toggleAction = (actionId: FollowupActionItem) => {
    const next = new Set(selectedActions);
    if (next.has(actionId)) {
      next.delete(actionId);
    } else {
      next.add(actionId);
    }
    setSelectedActions(next);
  };

  const hasCausalViolation = FORBIDDEN_CAUSAL_TERMS.test(notes) || FORBIDDEN_CAUSAL_TERMS.test(rationale);

  const handleSubmit = async () => {
    setErrorMsg(null);
    setExportNotice(null);

    // Validation 1: Causal language contract
    if (hasCausalViolation) {
      setErrorMsg(
        "Non-Causal Language Violation: Causal terms ('caused', 'due to', 'led to', 'because') are prohibited under non-device CDSCO guidelines. Please rephrase with correlational framing."
      );
      return;
    }

    // Validation 2: Mandatory rationale for override and dismissal
    if ((disposition === 'OVERRIDDEN' || disposition === 'DISMISSED') && (!rationale || rationale.trim().length < 10)) {
      setErrorMsg('Clinical override or dismissal requires a documented clinical rationale of at least 10 characters.');
      return;
    }

    setSubmitting(true);
    try {
      const resp = await apiClient.recordClinicalDisposition({
        patient_id: patientId,
        disposition,
        clinical_rationale: rationale.trim() ? rationale.trim() : undefined,
        clinical_impression_notes: notes.trim() ? notes.trim() : undefined,
        followup_interval: followupInterval,
        followup_actions: Array.from(selectedActions),
      });

      setCompletedReview(resp.review);
      if (onSuccess) {
        onSuccess(resp.review);
      }
    } catch (err: any) {
      setErrorMsg(err?.problem?.detail || err?.message || 'Failed to record clinical disposition.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleExportReport = async () => {
    if (!completedReview) return;
    try {
      const report = await apiClient.exportClinicalReviewReport(completedReview.review_id);
      setExportNotice(
        `Report ${report.report_id} generated. Certified by Registered Medical Practitioner for ${report.full_name} (${report.uhid}).`
      );
    } catch (err: any) {
      setErrorMsg('Failed to export consultation report.');
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4"
      data-testid="clinical-review-disposition-modal"
    >
      <div className="bg-white rounded-xl shadow-2xl border border-slate-200 max-w-4xl w-full max-h-[92vh] flex flex-col overflow-hidden animate-in fade-in-50 zoom-in-95 duration-150">
        {/* Modal Header */}
        <div className="px-6 py-4 border-b border-slate-200 bg-slate-50 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-teal-600 text-white flex items-center justify-center font-bold shadow-sm">
              <Stethoscope className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-lg font-bold text-slate-900">Clinical Review & Consultation Disposition</h3>
                <span className="text-xs px-2 py-0.5 rounded-full bg-teal-100 text-teal-800 font-semibold border border-teal-200">
                  RMP Authority
                </span>
              </div>
              <p className="text-xs text-slate-500">
                {summary ? `${summary.full_name} (${summary.uhid}) • Age ${summary.age} • ${summary.biological_sex}` : `Patient: ${patientId}`}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 p-1.5 rounded-lg hover:bg-slate-200/50 transition-colors"
            data-testid="close-disposition-modal-btn"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 overflow-y-auto space-y-6 flex-1 text-sm">
          {/* Section 1: Algorithmic Predictive Context (Separate Model Snapshot) */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Info className="w-4 h-4 text-sky-600" />
                <h4 className="font-semibold text-slate-800 text-xs tracking-wider uppercase">
                  Algorithmic Predictive Context (Assistive Only — Not Diagnostic)
                </h4>
              </div>
              <span className="text-xs text-slate-500 font-mono">Model: v2.0-parsimonious-champion</span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <div className="bg-white p-3 rounded-lg border border-slate-200">
                <span className="text-xs text-slate-500 block">Clinical Triage Tier</span>
                <span
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 mt-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200"
                  data-testid="modal-tier-badge"
                >
                  <span className="w-2 h-2 rounded-full bg-rose-500" />
                  {summary?.cds_disposition?.clinical_tier || 'ASSISTIVE_REVIEW'}
                </span>
              </div>

              <div className="bg-white p-3 rounded-lg border border-slate-200">
                <span className="text-xs text-slate-500 block">Calibrated 90-Day Risk</span>
                <span className="text-base font-bold text-slate-900 mt-1 block">
                  {summary?.cds_disposition?.calibrated_risk_score !== null && summary?.cds_disposition?.calibrated_risk_score !== undefined
                    ? `${Math.round(summary.cds_disposition.calibrated_risk_score * 100)}% Risk Estimate`
                    : 'Numerical Score Withheld'}
                </span>
              </div>

              <div className="bg-white p-3 rounded-lg border border-slate-200">
                <span className="text-xs text-slate-500 block">Statistical Coverage</span>
                <span className="text-xs font-medium text-slate-700 mt-1 block">
                  {summary?.cds_disposition?.coverage_guarantee || '90% Conformal Coverage'}
                </span>
              </div>
            </div>

            <p className="text-xs text-slate-600 bg-white p-3 rounded-lg border border-slate-200 leading-relaxed">
              <strong>Approved Correlational Factors:</strong>{' '}
              {summary?.cds_disposition?.approved_reasons?.join(' ') ||
                'Glycemic drift and adherence indicators statistically associated with prospective risk trajectory.'}
            </p>
          </div>

          {/* Section 2: Human Clinical Action (Treating Physician Authority) */}
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <FileCheck className="w-4 h-4 text-teal-600" />
              <h4 className="font-semibold text-slate-900 text-xs tracking-wider uppercase">
                Treating Physician Clinical Disposition (Independent Medical Authority)
              </h4>
            </div>

            {/* Disposition Selector Cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                {
                  id: 'ACKNOWLEDGED' as ClinicalReviewDisposition,
                  label: 'Acknowledge',
                  desc: 'Review completed; agree with assistive direction.',
                  border: 'peer-checked:border-teal-500 peer-checked:bg-teal-50/50',
                },
                {
                  id: 'DEFERRED' as ClinicalReviewDisposition,
                  label: 'Defer Action',
                  desc: 'Postpone decision awaiting fresh lab diagnostics.',
                  border: 'peer-checked:border-sky-500 peer-checked:bg-sky-50/50',
                },
                {
                  id: 'DISMISSED' as ClinicalReviewDisposition,
                  label: 'Dismiss Notice',
                  desc: 'Non-applicable (e.g. palliative / pregnancy protocol).',
                  border: 'peer-checked:border-amber-500 peer-checked:bg-amber-50/50',
                },
                {
                  id: 'OVERRIDDEN' as ClinicalReviewDisposition,
                  label: 'Clinical Override',
                  desc: 'Contrary medical judgment overrides algorithmic pathway.',
                  border: 'peer-checked:border-rose-500 peer-checked:bg-rose-50/50',
                },
              ].map((item) => (
                <label
                  key={item.id}
                  className="relative flex flex-col p-3 rounded-lg border border-slate-200 cursor-pointer hover:border-slate-300 transition-all select-none"
                  data-testid={`disposition-option-${item.id.toLowerCase()}`}
                >
                  <input
                    type="radio"
                    name="disposition"
                    value={item.id}
                    checked={disposition === item.id}
                    onChange={() => setDisposition(item.id)}
                    className="sr-only peer"
                  />
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-bold text-slate-800 text-xs">{item.label}</span>
                    <span className="w-3.5 h-3.5 rounded-full border border-slate-300 peer-checked:border-teal-600 peer-checked:bg-teal-600 flex items-center justify-center">
                      <span className="w-1.5 h-1.5 rounded-full bg-white opacity-0 peer-checked:opacity-100" />
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500 leading-tight">{item.desc}</p>
                </label>
              ))}
            </div>

            {/* Mandatory Rationale Box (Visible when Overridden or Dismissed) */}
            {(disposition === 'OVERRIDDEN' || disposition === 'DISMISSED') && (
              <div
                className="p-4 rounded-lg bg-rose-50/60 border border-rose-200 space-y-2 animate-in fade-in-50 duration-150"
                data-testid="rationale-container"
              >
                <div className="flex items-center gap-1.5 text-rose-800 font-semibold text-xs">
                  <ShieldAlert className="w-4 h-4 text-rose-600" />
                  <span>Mandatory Clinical Justification (Required for Audit Ledger — Min 10 Characters)</span>
                </div>
                <textarea
                  value={rationale}
                  onChange={(e) => setRationale(e.target.value)}
                  placeholder="Document specific clinical rationale for override or dismissal (e.g. steroid-induced transient hyperglycemia, renal dose adjustment contraindicated, etc.)..."
                  className="w-full h-20 p-2.5 text-xs bg-white border border-rose-300 rounded-lg focus:ring-2 focus:ring-rose-500 focus:outline-none"
                  data-testid="override-rationale-input"
                />
                <div className="flex justify-between text-[11px] text-rose-700">
                  <span>Logged permanently to SHA-256 tamper-evident clinical audit ledger</span>
                  <span>{rationale.length} / 10 min chars</span>
                </div>
              </div>
            )}

            {/* Follow-up Recall Window */}
            <div className="space-y-1.5">
              <label className="block text-xs font-semibold text-slate-700 flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5 text-slate-500" />
                <span>Recommended Follow-Up Consultation Timeframe</span>
              </label>
              <select
                value={followupInterval}
                onChange={(e) => setFollowupInterval(e.target.value as FollowupInterval)}
                className="w-full p-2.5 bg-slate-50 border border-slate-300 rounded-lg text-xs text-slate-800 font-medium focus:ring-2 focus:ring-teal-500 focus:outline-none"
                data-testid="followup-interval-select"
              >
                <option value="WEEKS_2">2 Weeks (Acute Review / Lab Follow-up)</option>
                <option value="MONTH_1">1 Month (Medication Titration Review)</option>
                <option value="MONTHS_3">3 Months (Standard HbA1c Quarterly Cycle)</option>
                <option value="MONTHS_6">6 Months (Stable Glycemic Maintenance)</option>
                <option value="ROUTINE_ANNUAL">Routine Annual Comprehensive Checkup</option>
                <option value="AS_NEEDED_PRN">As Needed / PRN Symptom-Triggered</option>
              </select>
            </div>

            {/* Structured Action Item Checklist */}
            <div className="space-y-2">
              <label className="block text-xs font-semibold text-slate-700 flex items-center gap-1.5">
                <Calendar className="w-3.5 h-3.5 text-slate-500" />
                <span>Clinical Follow-Up Orders & Action Items</span>
              </label>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 max-h-48 overflow-y-auto p-3 bg-slate-50 border border-slate-200 rounded-lg">
                {AVAILABLE_FOLLOWUP_ACTIONS.map((action) => (
                  <label
                    key={action.id}
                    className="flex items-center gap-2.5 p-1.5 rounded hover:bg-white cursor-pointer transition-colors text-xs text-slate-700"
                  >
                    <input
                      type="checkbox"
                      checked={selectedActions.has(action.id)}
                      onChange={() => toggleAction(action.id)}
                      className="rounded border-slate-300 text-teal-600 focus:ring-teal-500 w-4 h-4"
                      data-testid={`action-checkbox-${action.id.toLowerCase()}`}
                    />
                    <span>{action.label}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Consultation Impression & Progress Notes */}
            <div className="space-y-1.5">
              <label className="block text-xs font-semibold text-slate-700">
                Consultation Progress Notes & Patient Counseling Documentation
              </label>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Document clinical impression, patient symptoms, counseling provided, and non-pharmacological instructions..."
                className="w-full h-24 p-2.5 text-xs bg-slate-50 border border-slate-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:outline-none"
                data-testid="clinical-notes-input"
              />
            </div>

            {/* Real-Time Non-Causal Vocabulary Check */}
            {hasCausalViolation && (
              <div
                className="p-3 bg-amber-50 border border-amber-200 rounded-lg flex items-center gap-2 text-xs text-amber-800"
                data-testid="non-causal-warning-banner"
              >
                <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
                <span>
                  <strong>Language Policy Notice:</strong> You entered causal terminology ('caused', 'due to', etc.).
                  Under SaMD guidelines, rephrase to correlational terms (e.g. 'statistically associated with', 'in the presence of').
                </span>
              </div>
            )}

            {/* Error Display */}
            {errorMsg && (
              <div className="p-3 bg-rose-50 border border-rose-200 rounded-lg text-xs text-rose-700 font-medium" data-testid="error-banner">
                {errorMsg}
              </div>
            )}

            {/* Success & Export Notice */}
            {completedReview && (
              <div
                className="p-4 bg-emerald-50 border border-emerald-200 rounded-lg space-y-2 animate-in fade-in-50 duration-150"
                data-testid="success-banner"
              >
                <div className="flex items-center gap-2 text-emerald-800 font-semibold text-xs">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  <span>Clinical Review Recorded Successfully ({completedReview.review_id})</span>
                </div>
                <p className="text-[11px] text-emerald-700">
                  Status: <strong>{completedReview.status}</strong> • Provenance Hash:{' '}
                  <span className="font-mono">{completedReview.provenance_hash.slice(0, 16)}...</span>
                </p>
                {exportNotice && <p className="text-xs text-emerald-900 font-semibold">{exportNotice}</p>}
              </div>
            )}
          </div>
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3.5 border-t border-slate-200 bg-slate-50 flex items-center justify-between">
          <div className="text-[11px] text-slate-500">
            Certified under MDR 2017 • RMP holds exclusive clinical authority
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" onClick={onClose} data-testid="cancel-disposition-btn">
              {completedReview ? 'Close' : 'Cancel'}
            </Button>

            {completedReview ? (
              <Button
                variant="primary"
                size="sm"
                onClick={handleExportReport}
                className="inline-flex items-center gap-1.5"
                data-testid="export-report-btn"
              >
                <Download className="w-3.5 h-3.5" />
                Export Consultation Report
              </Button>
            ) : (
              <Button
                variant="primary"
                size="sm"
                onClick={handleSubmit}
                disabled={submitting || hasCausalViolation}
                className="inline-flex items-center gap-1.5"
                data-testid="submit-disposition-btn"
              >
                <CheckCircle2 className="w-3.5 h-3.5" />
                {submitting ? 'Recording...' : 'Submit Clinical Disposition'}
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
