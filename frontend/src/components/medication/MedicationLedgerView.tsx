import React, { useState } from 'react';
import type { MedicationEvent, PatientMedicationLedger } from '../../api/types';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card } from '../ui/Card';
import { Pill, AlertCircle, Clock, ShieldAlert, CheckCircle2, History, Filter } from 'lucide-react';

interface MedicationLedgerViewProps {
  ledger: PatientMedicationLedger;
  isLoading?: boolean;
  onRefresh?: () => void;
  onOpenImportWizard?: () => void;
}

export const MedicationLedgerView: React.FC<MedicationLedgerViewProps> = ({
  ledger,
  isLoading = false,
  onRefresh,
  onOpenImportWizard,
}) => {
  const [activeOnly, setActiveOnly] = useState<boolean>(false);
  const [searchFilter, setSearchFilter] = useState<string>('');

  const displayedEvents = (ledger.events || []).filter((event) => {
    if (activeOnly && !event.is_active) return false;
    if (searchFilter) {
      const q = searchFilter.toLowerCase();
      const matchName = event.medication_name.toLowerCase().includes(q);
      const matchBrand = (event.brand_name || '').toLowerCase().includes(q);
      const matchType = event.event_type.toLowerCase().includes(q);
      return matchName || matchBrand || matchType;
    }
    return true;
  });

  const getTaxonomyBadge = (eventType: MedicationEvent['event_type']) => {
    switch (eventType) {
      case 'PRESCRIPTION_ORDER':
        return <Badge variant="info">Rx Order</Badge>;
      case 'REGIMEN_START':
        return <Badge variant="stable">Regimen Start</Badge>;
      case 'DOSE_CHANGE':
        return <Badge variant="review">Dose Titration</Badge>;
      case 'DISCONTINUATION':
        return <Badge variant="critical">Discontinued</Badge>;
      case 'DISPENSING':
        return <Badge variant="neutral">Pharmacy Dispense</Badge>;
      case 'ADMINISTRATION':
        return <Badge variant="stable">Direct Admin</Badge>;
      case 'SELF_REPORT':
        return <Badge variant="review">Patient Recall</Badge>;
      case 'ADHERENCE_INSTRUMENT':
        return <Badge variant="info">Adherence Instrument</Badge>;
      default:
        return <Badge variant="neutral">{eventType}</Badge>;
    }
  };

  return (
    <div className="space-y-4" data-testid="medication-ledger-view">
      {/* Statutory Header Disclaimer */}
      <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 flex items-start gap-3">
        <ShieldAlert className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
        <div className="text-xs text-amber-900 leading-relaxed">
          <span className="font-semibold">Statutory Non-Device CDS Assertion (FDA 520(o) / CDSCO MDR 2017):</span>{' '}
          Medication records provide evidence-taxonomy tracking for registered clinicians. System{' '}
          <span className="font-bold underline">never infers or derives physiological drug ingestion</span> from
          prescriptions or pharmacy dispensing fulfillment.
        </div>
      </div>

      {/* Control Bar */}
      <Card className="p-4 bg-white shadow-sm border-slate-200">
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-50 text-indigo-700 rounded-lg">
              <Pill className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Patient Medication Ledger
              </h2>
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <span>Patient ID: <strong className="text-slate-800">{ledger.patient_id}</strong></span>
                <span>•</span>
                <span>Active Regimens: <strong className="text-emerald-700">{ledger.active_regimens_count}</strong></span>
                <span>•</span>
                <span>Total Recorded Events: {ledger.total_events}</span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Button
              variant={activeOnly ? 'primary' : 'outline'}
              size="sm"
              onClick={() => setActiveOnly(!activeOnly)}
              className="gap-1.5"
            >
              <Filter className="w-3.5 h-3.5" />
              {activeOnly ? 'Showing Active Only' : 'Show All Events'}
            </Button>
            {onOpenImportWizard && (
              <Button
                variant="outline"
                size="sm"
                onClick={onOpenImportWizard}
                className="gap-1.5"
              >
                <History className="w-3.5 h-3.5" />
                Import CSV / Excel
              </Button>
            )}
            {onRefresh && (
              <Button
                variant="ghost"
                size="sm"
                onClick={onRefresh}
                isLoading={isLoading}
              >
                Refresh
              </Button>
            )}
          </div>
        </div>

        {/* Search input */}
        <div className="mt-3">
          <input
            type="text"
            value={searchFilter}
            onChange={(e) => setSearchFilter(e.target.value)}
            placeholder="Search by drug name, brand, or event type..."
            className="w-full text-xs px-3 py-1.5 border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-indigo-500"
          />
        </div>
      </Card>

      {/* Ledger Table */}
      <Card className="overflow-hidden border-slate-200 bg-white">
        {displayedEvents.length === 0 ? (
          <div className="text-center py-12 text-slate-500 text-sm">
            <Pill className="w-8 h-8 mx-auto text-slate-300 mb-2" />
            No medication events recorded for this patient matching filter.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-slate-600 font-medium">
                  <th className="py-2.5 px-3">Medication & Regimen</th>
                  <th className="py-2.5 px-3">Evidence Taxonomy</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3">Decoupled Timestamps</th>
                  <th className="py-2.5 px-3">Source & Prescriber</th>
                  <th className="py-2.5 px-3 text-right">Idempotency & Audit</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {displayedEvents.map((event) => (
                  <tr
                    key={event.event_id}
                    className={`hover:bg-slate-50 transition-colors ${
                      !event.is_active ? 'bg-slate-50/50 text-slate-500' : ''
                    }`}
                  >
                    {/* Medication & Regimen */}
                    <td className="py-3 px-3">
                      <div className="font-semibold text-slate-900 text-sm flex items-center gap-1.5">
                        {event.medication_name}
                        {event.brand_name && (
                          <span className="text-xs font-normal text-slate-500">
                            ({event.brand_name})
                          </span>
                        )}
                      </div>
                      <div className="text-slate-600 mt-0.5">
                        {event.dose ? `${event.dose} ${event.dose_unit || 'mg'}` : 'Dose unspecified'}
                        {event.frequency && ` • ${event.frequency}`}
                        {event.route && ` • ${event.route}`}
                      </div>
                      {event.reason_for_change && (
                        <div className="text-[11px] text-amber-700 mt-1 italic">
                          Rationale: {event.reason_for_change}
                        </div>
                      )}
                    </td>

                    {/* Taxonomy & Evidence Tier */}
                    <td className="py-3 px-3">
                      <div className="space-y-1">
                        <div>{getTaxonomyBadge(event.event_type)}</div>
                        <div className="text-[11px] text-slate-500 font-mono">
                          Tier: {event.evidence_tier}
                        </div>
                      </div>
                    </td>

                    {/* Status */}
                    <td className="py-3 px-3">
                      {event.is_active ? (
                        <span className="inline-flex items-center gap-1 text-emerald-700 font-medium">
                          <CheckCircle2 className="w-3.5 h-3.5" /> Active
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-slate-400 font-medium">
                          <AlertCircle className="w-3.5 h-3.5" /> Stopped
                        </span>
                      )}
                      <div className="text-[11px] text-slate-400 mt-0.5">
                        Ingestion Inferred: <strong className="text-slate-600">No</strong>
                      </div>
                    </td>

                    {/* Timestamps */}
                    <td className="py-3 px-3 font-mono text-[11px] text-slate-600 space-y-0.5">
                      <div className="flex items-center gap-1" title="Effective physiological / event time">
                        <Clock className="w-3 h-3 text-indigo-500 shrink-0" />
                        <span>Eff: {event.timestamps.effective_time.slice(0, 16).replace('T', ' ')}</span>
                      </div>
                      <div className="text-[10px] text-slate-400">
                        Rec: {event.timestamps.recorded_time.slice(0, 16).replace('T', ' ')}
                      </div>
                      <div className="text-[10px] text-slate-400">
                        Ingested: {event.timestamps.received_time.slice(0, 16).replace('T', ' ')}
                      </div>
                    </td>

                    {/* Source & Prescriber */}
                    <td className="py-3 px-3 text-slate-600">
                      <div className="font-medium text-slate-800">{event.source_system}</div>
                      {event.prescriber_name && (
                        <div className="text-[11px] text-slate-500">
                          {event.prescriber_name}
                          {event.prescriber_reg_no && ` [${event.prescriber_reg_no}]`}
                        </div>
                      )}
                    </td>

                    {/* Idempotency & Audit Hash */}
                    <td className="py-3 px-3 text-right font-mono text-[11px] text-slate-400">
                      <div title={`Event ID: ${event.event_id}`}>
                        {event.event_id.slice(0, 12)}...
                      </div>
                      <div className="text-[10px] text-slate-400" title={`SHA-256 Key: ${event.idempotency_key}`}>
                        Key: {event.idempotency_key.slice(0, 8)}...
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
};
