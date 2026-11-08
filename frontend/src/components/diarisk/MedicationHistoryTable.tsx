import { type FC } from 'react';
import type { MedicationHistoryItem } from './types';
import { Pill, ShieldCheck } from 'lucide-react';

interface MedicationHistoryTableProps {
  medications: MedicationHistoryItem[];
  onViewDetails?: () => void;
}

export const MedicationHistoryTable: FC<MedicationHistoryTableProps> = ({
  medications,
  onViewDetails,
}) => {
  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-3">
          <div className="flex items-center gap-2">
            <Pill className="w-4 h-4 text-blue-600" />
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
              Medication History & Response
            </h3>
          </div>
          <button
            onClick={onViewDetails}
            className="text-[11px] font-semibold text-blue-600 hover:text-blue-800 transition-colors"
          >
            View Details
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-100 text-[10px] text-slate-500 font-bold uppercase tracking-wider">
                <th className="pb-2">Medication</th>
                <th className="pb-2">Dose</th>
                <th className="pb-2">Start Date</th>
                <th className="pb-2">Status</th>
                <th className="pb-2 min-w-[120px]">Adherence (Last 30 days)</th>
                <th className="pb-2">Response Indicator</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {medications.map((m) => (
                <tr key={m.id} className="hover:bg-slate-50/80 transition-colors">
                  <td className="py-2.5 font-bold text-slate-900">{m.name}</td>
                  <td className="py-2.5 text-slate-600">{m.dose}</td>
                  <td className="py-2.5 text-slate-500">{m.startDate}</td>
                  <td className="py-2.5">
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {m.status}
                    </span>
                  </td>
                  <td className="py-2.5">
                    <div className="flex items-center gap-2">
                      <div className="w-20 bg-slate-100 rounded-full h-2 overflow-hidden">
                        <div
                          className={`h-full rounded-full transition-all ${
                            m.adherencePercent >= 80
                              ? 'bg-emerald-500'
                              : m.adherencePercent >= 60
                              ? 'bg-amber-500'
                              : 'bg-rose-500'
                          }`}
                          style={{ width: `${m.adherencePercent}%` }}
                        />
                      </div>
                      <span className="text-[11px] font-bold text-slate-700 tabular-nums">
                        {m.adherencePercent}%
                      </span>
                    </div>
                  </td>
                  <td className="py-2.5">
                    <span
                      className={`text-[10px] font-semibold px-2 py-0.5 rounded border inline-flex items-center gap-1 ${
                        m.responseIndicator === 'Good response'
                          ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                          : m.responseIndicator === 'Partial response'
                          ? 'bg-amber-50 text-amber-700 border-amber-200'
                          : 'bg-rose-50 text-rose-700 border-rose-200'
                      }`}
                    >
                      <span
                        className={`w-1.5 h-1.5 rounded-full ${
                          m.responseIndicator === 'Good response'
                            ? 'bg-emerald-500'
                            : m.responseIndicator === 'Partial response'
                            ? 'bg-amber-500'
                            : 'bg-rose-500'
                        }`}
                      />
                      {m.responseIndicator}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="mt-3 pt-2 border-t border-slate-100 text-[10px] text-slate-500 flex items-center justify-between">
        <span className="flex items-center gap-1 text-slate-600">
          <ShieldCheck className="w-3.5 h-3.5 text-blue-600" />
          5-Tier Semantic Hierarchy enforced (Prescription != Ingestion)
        </span>
        <span className="text-slate-400">PDC Metric derived from Pharmacy Fulfillment</span>
      </div>
    </div>
  );
};
