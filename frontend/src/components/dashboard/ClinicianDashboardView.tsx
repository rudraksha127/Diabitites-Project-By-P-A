import { FC, useState, useEffect } from 'react';
import {
  Clock,
  Filter,
  Info,
  RefreshCw,
  Search,
  Sparkles,
  Users,
} from 'lucide-react';
import type { ReviewQueuePriority, ReviewQueueResponse } from '../../api/types';
import { apiClient } from '../../api/client';
import { Button } from '../ui/Button';
import { ErrorDisplay } from '../ui/ErrorDisplay';

export interface ClinicianDashboardViewProps {
  onSelectPatient: (patientId: string) => void;
  onOpenPreVisitSummary: (patientId: string) => void;
  onOpenDisposition?: (patientId: string) => void;
}

export const ClinicianDashboardView: FC<ClinicianDashboardViewProps> = ({
  onSelectPatient,
  onOpenPreVisitSummary,
  onOpenDisposition,
}) => {
  const [queueData, setQueueData] = useState<ReviewQueueResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<any>(null);

  // Filters
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [selectedPriority, setSelectedPriority] = useState<string>('ALL');
  const [selectedFreshness, setSelectedFreshness] = useState<string>('ALL');

  const fetchQueue = async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await apiClient.getReviewQueue({
        priority: selectedPriority !== 'ALL' ? selectedPriority : undefined,
        freshness: selectedFreshness !== 'ALL' ? selectedFreshness : undefined,
        search: searchQuery.trim() ? searchQuery.trim() : undefined,
      });
      setQueueData(resp);
    } catch (err: any) {
      setError(err?.problem || { detail: 'Unable to connect to outpatient queue service.', title: 'Network Failure' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const handler = setTimeout(() => {
      fetchQueue();
    }, searchQuery ? 200 : 0);
    return () => clearTimeout(handler);
  }, [selectedPriority, selectedFreshness, searchQuery]);

  // Priority Badge Helper
  const renderPriorityBadge = (priority: ReviewQueuePriority, _tier: string, riskScore?: number | null) => {
    switch (priority) {
      case 'HIGH_PRIORITY_REVIEW':
        return (
          <span
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200"
            data-testid="priority-badge-red"
          >
            <span className="w-2 h-2 rounded-full bg-rose-500 animate-pulse" />
            High-Priority Review {riskScore ? `(${Math.round(riskScore * 100)}%)` : ''}
          </span>
        );
      case 'ELEVATED_CARE_COORDINATION':
        return (
          <span
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200"
            data-testid="priority-badge-amber"
          >
            <span className="w-2 h-2 rounded-full bg-amber-500" />
            Care Coordinator Follow-Up
          </span>
        );
      case 'ROUTINE_MONITORING':
        return (
          <span
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200"
            data-testid="priority-badge-green"
          >
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            Routine Monitoring
          </span>
        );
      case 'DATA_SUFFICIENCY_DEFICIT':
        return (
          <span
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-300"
            data-testid="priority-badge-abstained"
          >
            <Info className="w-3.5 h-3.5 text-slate-500" />
            Data Deficit (Abstained)
          </span>
        );
      case 'UNEVALUATED_NEW_PATIENT':
      default:
        return (
          <span
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200"
            data-testid="priority-badge-new"
          >
            <Sparkles className="w-3.5 h-3.5 text-blue-500" />
            Fresh Intake (No Data)
          </span>
        );
    }
  };

  // Freshness Pill Helper
  const renderFreshnessBadge = (category: string, days?: number | null) => {
    switch (category) {
      case 'FRESH_UNDER_90D':
        return (
          <span className="text-[10px] px-1.5 py-0.5 rounded font-mono bg-emerald-50 text-emerald-700 border border-emerald-200">
            {days ? `${Math.round(days)}d ago` : '< 90d (Fresh)'}
          </span>
        );
      case 'MODERATE_90_180D':
        return (
          <span className="text-[10px] px-1.5 py-0.5 rounded font-mono bg-blue-50 text-blue-700 border border-blue-200">
            {days ? `${Math.round(days)}d ago` : '90-180d'}
          </span>
        );
      case 'STALE_OVER_180D':
        return (
          <span className="text-[10px] px-1.5 py-0.5 rounded font-mono bg-amber-50 text-amber-700 border border-amber-200">
            {days ? `${Math.round(days)}d ago` : '> 180d'}
          </span>
        );
      case 'CRITICAL_STALE':
        return (
          <span className="text-[10px] px-1.5 py-0.5 rounded font-mono bg-rose-50 text-rose-700 border border-rose-200">
            {days ? `${Math.round(days)}d (Stale)` : 'Stale (> 18m)'}
          </span>
        );
      case 'NO_RECORDS':
      default:
        return (
          <span className="text-[10px] px-1.5 py-0.5 rounded font-mono bg-slate-100 text-slate-500">
            No Records
          </span>
        );
    }
  };

  const summary = queueData?.summary;
  const items = queueData?.items || [];

  return (
    <div className="space-y-6" data-testid="clinician-dashboard-view">
      {/* Top Banner & Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-bold text-slate-900 tracking-tight">
              Outpatient Consultation Review Queue
            </h1>
            <span className="text-xs px-2.5 py-0.5 rounded-full font-semibold bg-primary-100 text-primary-800 border border-primary-200">
              Today&apos;s Clinic Roster
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1 max-w-2xl">
            Prioritizes consultations based on non-device clinical trajectories, medication adherence patterns, and data sufficiency standards (BR-CDS-003).
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="secondary"
            size="sm"
            onClick={fetchQueue}
            disabled={loading}
            data-testid="queue-refresh-btn"
            className="flex items-center gap-1.5 text-xs"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh Queue
          </Button>
        </div>
      </div>

      {/* Aggregate Triage Metric Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3" data-testid="queue-summary-cards">
        <button
          onClick={() => setSelectedPriority('ALL')}
          className={`p-3 rounded-lg border text-left transition-all ${
            selectedPriority === 'ALL'
              ? 'bg-primary-50 border-primary-300 ring-2 ring-primary-500/20'
              : 'bg-white border-slate-200 hover:bg-slate-50'
          }`}
        >
          <span className="text-xs text-slate-500 block">Total In Queue</span>
          <span className="text-2xl font-bold text-slate-900 tabular-nums">
            {summary?.total_in_queue ?? 0}
          </span>
        </button>

        <button
          onClick={() => setSelectedPriority('HIGH_PRIORITY_REVIEW')}
          className={`p-3 rounded-lg border text-left transition-all ${
            selectedPriority === 'HIGH_PRIORITY_REVIEW'
              ? 'bg-rose-50 border-rose-300 ring-2 ring-rose-500/20'
              : 'bg-white border-slate-200 hover:bg-rose-50/50'
          }`}
        >
          <span className="text-xs text-rose-600 font-medium block">High Priority</span>
          <span className="text-2xl font-bold text-rose-700 tabular-nums">
            {summary?.high_priority_count ?? 0}
          </span>
        </button>

        <button
          onClick={() => setSelectedPriority('ELEVATED_CARE_COORDINATION')}
          className={`p-3 rounded-lg border text-left transition-all ${
            selectedPriority === 'ELEVATED_CARE_COORDINATION'
              ? 'bg-amber-50 border-amber-300 ring-2 ring-amber-500/20'
              : 'bg-white border-slate-200 hover:bg-amber-50/50'
          }`}
        >
          <span className="text-xs text-amber-600 font-medium block">Coordinator Care</span>
          <span className="text-2xl font-bold text-amber-700 tabular-nums">
            {summary?.elevated_coordination_count ?? 0}
          </span>
        </button>

        <button
          onClick={() => setSelectedPriority('ROUTINE_MONITORING')}
          className={`p-3 rounded-lg border text-left transition-all ${
            selectedPriority === 'ROUTINE_MONITORING'
              ? 'bg-emerald-50 border-emerald-300 ring-2 ring-emerald-500/20'
              : 'bg-white border-slate-200 hover:bg-emerald-50/50'
          }`}
        >
          <span className="text-xs text-emerald-600 font-medium block">Routine Follow-up</span>
          <span className="text-2xl font-bold text-emerald-700 tabular-nums">
            {summary?.routine_monitoring_count ?? 0}
          </span>
        </button>

        <button
          onClick={() => setSelectedPriority('DATA_SUFFICIENCY_DEFICIT')}
          className={`p-3 rounded-lg border text-left transition-all ${
            selectedPriority === 'DATA_SUFFICIENCY_DEFICIT'
              ? 'bg-slate-100 border-slate-400 ring-2 ring-slate-500/20'
              : 'bg-white border-slate-200 hover:bg-slate-50'
          }`}
        >
          <span className="text-xs text-slate-600 font-medium block">Data Deficit</span>
          <span className="text-2xl font-bold text-slate-800 tabular-nums">
            {summary?.data_deficit_count ?? 0}
          </span>
        </button>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 flex flex-col sm:flex-row items-center justify-between gap-3 shadow-sm">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search by name, UHID, or phone..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            data-testid="queue-search-input"
            className="w-full pl-9 pr-3 py-1.5 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 bg-white"
          />
        </div>

        <div className="flex items-center gap-3 w-full sm:w-auto justify-end">
          <div className="flex items-center gap-1.5">
            <Filter className="w-3.5 h-3.5 text-slate-400" />
            <span className="text-xs text-slate-500">Freshness:</span>
            <select
              value={selectedFreshness}
              onChange={(e) => setSelectedFreshness(e.target.value)}
              data-testid="queue-freshness-select"
              className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-white focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="ALL">All Recencies</option>
              <option value="FRESH_UNDER_90D">Fresh (&lt; 90 days)</option>
              <option value="MODERATE_90_180D">Moderate (90-180 days)</option>
              <option value="STALE_OVER_180D">Stale (&gt; 180 days)</option>
              <option value="CRITICAL_STALE">Critical Stale (&gt; 18 months)</option>
              <option value="NO_RECORDS">No Records</option>
            </select>
          </div>
        </div>
      </div>

      {/* Main Review Queue Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        {error && (
          <div className="p-4 border-b border-slate-200">
            <ErrorDisplay problem={error} onRetry={fetchQueue} />
          </div>
        )}

        {loading ? (
          <div className="p-8 space-y-4" data-testid="queue-loading-skeleton">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="animate-pulse flex items-center justify-between gap-4 py-3 border-b border-slate-100">
                <div className="flex items-center gap-3 w-1/3">
                  <div className="w-9 h-9 rounded-full bg-slate-200" />
                  <div className="space-y-1.5 flex-1">
                    <div className="h-3.5 bg-slate-200 rounded w-3/4" />
                    <div className="h-2.5 bg-slate-200 rounded w-1/2" />
                  </div>
                </div>
                <div className="h-6 bg-slate-200 rounded-full w-28" />
                <div className="h-4 bg-slate-200 rounded w-36" />
                <div className="h-8 bg-slate-200 rounded w-24" />
              </div>
            ))}
          </div>
        ) : items.length === 0 ? (
          <div className="p-12 text-center space-y-3" data-testid="queue-empty-state">
            <div className="w-12 h-12 rounded-full bg-slate-100 flex items-center justify-center text-slate-400 mx-auto">
              <Users className="w-6 h-6" />
            </div>
            <h3 className="text-sm font-semibold text-slate-800">No Consultations In Queue</h3>
            <p className="text-xs text-slate-500 max-w-md mx-auto">
              No patients match the selected priority or freshness filters. Patients checked in at reception will appear here automatically.
            </p>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => {
                setSelectedPriority('ALL');
                setSelectedFreshness('ALL');
                setSearchQuery('');
              }}
              className="text-xs mt-2"
            >
              Reset Filters
            </Button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse" data-testid="queue-table">
              <thead className="bg-slate-50/80 text-[11px] font-semibold text-slate-500 uppercase tracking-wider border-b border-slate-200">
                <tr>
                  <th className="px-4 py-3">Patient / UHID</th>
                  <th className="px-4 py-3">Slot / Status</th>
                  <th className="px-4 py-3">Triage Priority</th>
                  <th className="px-4 py-3">Latest Labs &amp; Freshness</th>
                  <th className="px-4 py-3">Approved Non-Diagnostic Reason</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-xs">
                {items.map((item) => (
                  <tr
                    key={item.queue_id}
                    className="hover:bg-slate-50/60 transition-colors"
                    data-testid={`queue-row-${item.queue_id}`}
                  >
                    {/* Patient / UHID */}
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2.5">
                        <div className="w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center text-slate-600 font-semibold text-xs shrink-0">
                          {item.full_name.charAt(0)}
                        </div>
                        <div>
                          <span className="font-semibold text-slate-900 block">
                            {item.full_name}
                          </span>
                          <span className="text-[11px] text-slate-500 font-mono">
                            {item.uhid} • {item.age}y {item.biological_sex}
                          </span>
                        </div>
                      </div>
                    </td>

                    {/* Slot / Status */}
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-1.5 text-slate-700">
                        <Clock className="w-3.5 h-3.5 text-slate-400" />
                        <span className="font-medium">{item.appointment_time}</span>
                      </div>
                      <span className="text-[10px] px-1.5 py-0.5 rounded font-medium mt-1 inline-block bg-slate-100 text-slate-600">
                        {item.queue_status.replace('_', ' ')}
                      </span>
                    </td>

                    {/* Triage Priority */}
                    <td className="px-4 py-3">
                      {renderPriorityBadge(item.priority, item.clinical_tier, item.calibrated_risk_score)}
                    </td>

                    {/* Latest Labs */}
                    <td className="px-4 py-3">
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="font-medium text-slate-900 tabular-nums">
                            HbA1c: {item.last_hba1c !== null && item.last_hba1c !== undefined ? `${item.last_hba1c}%` : '—'}
                          </span>
                          {renderFreshnessBadge(item.freshness_category, item.freshness_days)}
                        </div>
                        <span className="text-[11px] text-slate-500 block">
                          eGFR: {item.last_egfr ?? '—'} • BP: {item.last_bp ?? '—'}
                        </span>
                      </div>
                    </td>

                    {/* Approved Reason */}
                    <td className="px-4 py-3 max-w-xs">
                      <p className="text-[11px] text-slate-600 leading-snug line-clamp-2" title={item.approved_clinical_reason}>
                        {item.approved_clinical_reason}
                      </p>
                    </td>

                    {/* Actions */}
                    <td className="px-4 py-3 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => onOpenPreVisitSummary(item.patient_id)}
                          data-testid={`queue-summary-btn-${item.queue_id}`}
                          className="text-xs px-2.5 py-1"
                        >
                          30s Summary
                        </Button>
                        {onOpenDisposition && (
                          <Button
                            variant="primary"
                            size="sm"
                            onClick={() => onOpenDisposition(item.patient_id)}
                            data-testid={`queue-disposition-btn-${item.queue_id}`}
                            className="text-xs px-2.5 py-1"
                          >
                            Review &amp; Plan
                          </Button>
                        )}
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => onSelectPatient(item.patient_id)}
                          data-testid={`queue-timeline-btn-${item.queue_id}`}
                          className="text-xs px-2.5 py-1"
                        >
                          Timeline
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
