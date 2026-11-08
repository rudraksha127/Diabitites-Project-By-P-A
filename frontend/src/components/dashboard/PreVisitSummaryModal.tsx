import { FC } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  FileText,
  Info,
  Pill,
  ShieldAlert,
  TrendingDown,
  TrendingUp,
  User,
  X,
} from 'lucide-react';
import type { PreVisitSummary } from '../../api/types';
import { Button } from '../ui/Button';

export interface PreVisitSummaryModalProps {
  isOpen: boolean;
  onClose: () => void;
  summary: PreVisitSummary | null;
  onOpenTimeline: (patientId: string) => void;
  onAcknowledge?: () => void;
  onOpenDisposition?: (patientId: string) => void;
}

export const PreVisitSummaryModal: FC<PreVisitSummaryModalProps> = ({
  isOpen,
  onClose,
  summary,
  onOpenTimeline,
  onAcknowledge,
  onOpenDisposition,
}) => {
  if (!isOpen || !summary) return null;

  const { trajectory_glance, cds_disposition, active_regimens, recent_labs } = summary;

  // Tier styling maps
  const getTierBadge = (tier: string) => {
    switch (tier) {
      case 'RED':
        return {
          bg: 'bg-rose-50 border-rose-200 text-rose-900',
          badge: 'bg-rose-100 text-rose-800 border-rose-300',
          icon: <AlertTriangle className="w-5 h-5 text-rose-600 shrink-0" />,
          title: 'High-Priority Glycemic Trajectory Review Advised',
        };
      case 'AMBER':
        return {
          bg: 'bg-amber-50 border-amber-200 text-amber-900',
          badge: 'bg-amber-100 text-amber-800 border-amber-300',
          icon: <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0" />,
          title: 'Care Coordinator Follow-Up Advised',
        };
      case 'GREEN':
        return {
          bg: 'bg-emerald-50 border-emerald-200 text-emerald-900',
          badge: 'bg-emerald-100 text-emerald-800 border-emerald-300',
          icon: <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />,
          title: 'Routine Outpatient Follow-Up Indicated',
        };
      case 'ABSTAINED':
        return {
          bg: 'bg-slate-100 border-slate-300 text-slate-800',
          badge: 'bg-slate-200 text-slate-700 border-slate-300',
          icon: <Info className="w-5 h-5 text-slate-600 shrink-0" />,
          title: 'CDS Abstained — Data Sufficiency Deficit (BR-CDS-003)',
        };
      case 'NO_DATA':
      default:
        return {
          bg: 'bg-blue-50 border-blue-200 text-blue-900',
          badge: 'bg-blue-100 text-blue-800 border-blue-300',
          icon: <Info className="w-5 h-5 text-blue-600 shrink-0" />,
          title: 'Fresh Intake — Baseline Testing Indicated',
        };
    }
  };

  const tierMeta = getTierBadge(cds_disposition.clinical_tier);

  return (
    <div
      className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-labelledby="summary-modal-title"
      data-testid="pre-visit-summary-modal"
    >
      <div className="bg-white rounded-xl shadow-2xl border border-slate-200 w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between bg-slate-50">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center text-primary-700 font-semibold">
              <User className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 id="summary-modal-title" className="text-lg font-bold text-slate-900">
                  {summary.full_name}
                </h2>
                <span className="text-xs px-2 py-0.5 rounded-full font-mono bg-slate-200 text-slate-700">
                  {summary.uhid}
                </span>
                {summary.abha_id && (
                  <span className="text-xs px-2 py-0.5 rounded-full bg-blue-100 text-blue-700 border border-blue-200">
                    ABHA: {summary.abha_id}
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-500">
                {summary.age} yrs • {summary.biological_sex === 'M' ? 'Male' : summary.biological_sex === 'F' ? 'Female' : 'Other'} • Phone: {summary.phone_masked} • Diabetologist: {summary.primary_diabetologist}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            data-testid="pre-visit-close-btn"
            className="text-slate-400 hover:text-slate-600 rounded-lg p-1.5 transition-colors focus:ring-2 focus:ring-primary-500"
            aria-label="Close Summary Modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 overflow-y-auto space-y-6">
          {/* Section 1: 4-Card Glanceable Trajectory Header */}
          <div>
            <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
              Longitudinal Glycemic &amp; Metabolic Baseline
            </h3>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {/* HbA1c Card */}
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <span className="text-xs text-slate-500 block">Latest HbA1c</span>
                <div className="flex items-baseline gap-1 mt-1">
                  <span className="text-2xl font-bold tabular-nums text-slate-900">
                    {trajectory_glance.latest_hba1c !== null && trajectory_glance.latest_hba1c !== undefined
                      ? trajectory_glance.latest_hba1c
                      : '—'}
                  </span>
                  <span className="text-xs text-slate-500">%</span>
                </div>
                {trajectory_glance.hba1c_delta !== null && trajectory_glance.hba1c_delta !== undefined && (
                  <div className="flex items-center gap-1 mt-1 text-xs">
                    {trajectory_glance.hba1c_delta > 0 ? (
                      <TrendingUp className="w-3.5 h-3.5 text-rose-500" />
                    ) : (
                      <TrendingDown className="w-3.5 h-3.5 text-emerald-500" />
                    )}
                    <span className={trajectory_glance.hba1c_delta > 0 ? 'text-rose-600 font-medium' : 'text-emerald-600 font-medium'}>
                      {trajectory_glance.hba1c_delta > 0 ? `+${trajectory_glance.hba1c_delta}` : trajectory_glance.hba1c_delta}%
                    </span>
                    <span className="text-slate-400 text-[10px]">from base</span>
                  </div>
                )}
                {trajectory_glance.latest_hba1c_date && (
                  <span className="text-[10px] text-slate-400 block mt-0.5">
                    {trajectory_glance.latest_hba1c_date}
                  </span>
                )}
              </div>

              {/* eGFR Card */}
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <span className="text-xs text-slate-500 block">Renal eGFR</span>
                <div className="flex items-baseline gap-1 mt-1">
                  <span className="text-2xl font-bold tabular-nums text-slate-900">
                    {trajectory_glance.latest_egfr !== null && trajectory_glance.latest_egfr !== undefined
                      ? trajectory_glance.latest_egfr
                      : '—'}
                  </span>
                  <span className="text-xs text-slate-500">mL/min</span>
                </div>
                <div className="mt-1 text-xs">
                  <span className={`inline-block px-1.5 py-0.5 rounded text-[10px] font-medium ${
                    (trajectory_glance.latest_egfr ?? 90) < 60
                      ? 'bg-amber-100 text-amber-800'
                      : 'bg-emerald-100 text-emerald-800'
                  }`}>
                    {(trajectory_glance.latest_egfr ?? 90) < 60 ? 'CKD Stage 3' : 'Normal Renal'}
                  </span>
                </div>
              </div>

              {/* BP Card */}
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <span className="text-xs text-slate-500 block">Blood Pressure</span>
                <div className="flex items-baseline gap-1 mt-1">
                  <span className="text-xl font-bold tabular-nums text-slate-900">
                    {trajectory_glance.latest_bp || '—'}
                  </span>
                  <span className="text-xs text-slate-500">mmHg</span>
                </div>
                <span className="text-[10px] text-slate-400 block mt-1">
                  Mean SBP: {trajectory_glance.mean_sbp_90d ? `${trajectory_glance.mean_sbp_90d} mmHg` : 'N/A'}
                </span>
              </div>

              {/* Adherence Card */}
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <span className="text-xs text-slate-500 block">Adherence (PDC)</span>
                <div className="flex items-baseline gap-1 mt-1">
                  <span className="text-2xl font-bold tabular-nums text-slate-900">
                    {trajectory_glance.adherence_pdc_180d !== null && trajectory_glance.adherence_pdc_180d !== undefined
                      ? `${Math.round(trajectory_glance.adherence_pdc_180d * 100)}%`
                      : 'N/A'}
                  </span>
                </div>
                <div className="mt-1 text-xs">
                  <span className={`inline-block px-1.5 py-0.5 rounded text-[10px] font-medium ${
                    trajectory_glance.adherence_gap_detected
                      ? 'bg-amber-100 text-amber-800'
                      : 'bg-emerald-100 text-emerald-800'
                  }`}>
                    {trajectory_glance.adherence_gap_detected ? 'Refill Gap Detected' : 'Refill Stable'}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Section 2: Clinical Decision Support Disposition */}
          <div
            className={`border rounded-xl p-4 ${tierMeta.bg}`}
            data-testid="cds-disposition-card"
          >
            <div className="flex items-start gap-3">
              {tierMeta.icon}
              <div className="flex-1">
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <h4 className="font-semibold text-sm">
                    {tierMeta.title}
                  </h4>
                  <div className="flex items-center gap-2">
                    {cds_disposition.calibrated_risk_score !== null && cds_disposition.calibrated_risk_score !== undefined && (
                      <span className="text-xs px-2 py-0.5 rounded-full font-mono font-medium bg-white/80 border border-current">
                        Risk: {Math.round(cds_disposition.calibrated_risk_score * 100)}%
                      </span>
                    )}
                    <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/60 font-medium">
                      {cds_disposition.coverage_guarantee}
                    </span>
                  </div>
                </div>

                {/* Approved Non-Diagnostic Reasons */}
                <div className="mt-3 space-y-1">
                  {cds_disposition.approved_reasons.map((r, idx) => (
                    <p key={idx} className="text-xs leading-relaxed opacity-90 flex items-start gap-1.5">
                      <span className="select-none">•</span>
                      <span>{r}</span>
                    </p>
                  ))}
                </div>

                {/* Actionable Clinical Checklist */}
                {cds_disposition.actionable_checklist.length > 0 && (
                  <div className="mt-4 pt-3 border-t border-current/20">
                    <span className="text-[11px] font-semibold uppercase tracking-wider block mb-1 opacity-80">
                      Recommended Next Clinical Steps
                    </span>
                    <ul className="space-y-1 text-xs opacity-90">
                      {cds_disposition.actionable_checklist.map((item, idx) => (
                        <li key={idx} className="flex items-center gap-1.5">
                          <CheckCircle2 className="w-3.5 h-3.5 shrink-0 opacity-70" />
                          <span>{item}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Section 3: Active Regimens (5-Tier Medication Evidence) */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                <Pill className="w-4 h-4 text-slate-400" />
                Active Medication Regimens (5-Tier Semantic Ledger)
              </h3>
              <span className="text-xs text-slate-400 font-mono">
                {active_regimens.length} active
              </span>
            </div>

            {active_regimens.length === 0 ? (
              <div className="text-xs text-slate-400 italic bg-slate-50 rounded-lg p-3 text-center border border-dashed border-slate-200">
                No active medications recorded in ledger.
              </div>
            ) : (
              <div className="border border-slate-200 rounded-lg divide-y divide-slate-100 overflow-hidden text-xs">
                {active_regimens.map((med, idx) => (
                  <div key={idx} className="p-3 bg-white hover:bg-slate-50/50 flex items-center justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-slate-900">
                          {med.brand_or_molecule_name}
                        </span>
                        <span className="text-[10px] px-1.5 py-0.5 rounded font-mono bg-purple-50 text-purple-700 border border-purple-200">
                          {med.evidence_tier.replace('TIER_', 'Tier ')}
                        </span>
                      </div>
                      <span className="text-slate-500 block mt-0.5">
                        {med.dosage_and_frequency} • Supply: {med.days_of_supply ?? 'N/A'} days
                      </span>
                    </div>
                    <div className="text-right text-[11px] text-slate-400">
                      <span>Started: {med.start_date}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Section 4: Recent Certified Laboratory Observations */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                <FileText className="w-4 h-4 text-slate-400" />
                Recent Laboratory Observations &amp; Provenance
              </h3>
            </div>

            {recent_labs.length === 0 ? (
              <div className="text-xs text-slate-400 italic bg-slate-50 rounded-lg p-3 text-center border border-dashed border-slate-200">
                No recent laboratory observations logged.
              </div>
            ) : (
              <div className="border border-slate-200 rounded-lg overflow-hidden text-xs">
                <table className="w-full text-left divide-y divide-slate-200">
                  <thead className="bg-slate-50 text-[11px] text-slate-500 font-semibold">
                    <tr>
                      <th className="px-3 py-2">Test Name</th>
                      <th className="px-3 py-2">Value</th>
                      <th className="px-3 py-2">Draw Time (Effective)</th>
                      <th className="px-3 py-2">Source Laboratory</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 bg-white">
                    {recent_labs.map((lab, idx) => (
                      <tr key={idx} className="hover:bg-slate-50/50">
                        <td className="px-3 py-2 font-medium text-slate-900">
                          {lab.test_name}
                        </td>
                        <td className="px-3 py-2 font-mono tabular-nums">
                          {lab.canonical_value} {lab.canonical_unit}
                        </td>
                        <td className="px-3 py-2 text-slate-500 text-[11px]">
                          {lab.effective_time.substring(0, 16).replace('T', ' ')}
                        </td>
                        <td className="px-3 py-2 text-slate-500 text-[11px] truncate max-w-[200px]" title={lab.lab_facility_name}>
                          {lab.lab_facility_name}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>

        {/* Footer & Actions */}
        <div className="px-6 py-3 border-t border-slate-200 bg-slate-50 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-[11px] text-slate-500 text-center sm:text-left">
            <ShieldAlert className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <span>
              <strong>Non-Device CDS:</strong> Informational support under US FDA 520(o) and CDSCO MDR 2017. RMP retains full medical authority.
            </span>
          </div>

          <div className="flex items-center gap-2 w-full sm:w-auto justify-end">
            <Button
              variant="secondary"
              onClick={() => onOpenTimeline(summary.patient_id)}
              data-testid="pre-visit-open-timeline-btn"
              className="text-xs"
            >
              Open Timeline
            </Button>
            {onOpenDisposition && (
              <Button
                variant="primary"
                onClick={() => {
                  onClose();
                  onOpenDisposition(summary.patient_id);
                }}
                data-testid="pre-visit-disposition-btn"
                className="text-xs"
              >
                Review &amp; Care Plan
              </Button>
            )}
            <Button
              variant="outline"
              onClick={() => {
                if (onAcknowledge) onAcknowledge();
                onClose();
              }}
              data-testid="pre-visit-acknowledge-btn"
              className="text-xs"
            >
              Close
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};
