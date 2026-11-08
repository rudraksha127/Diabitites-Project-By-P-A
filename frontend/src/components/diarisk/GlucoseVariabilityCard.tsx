import { type FC } from 'react';
import type { GlucoseVariability } from './types';
import { Info } from 'lucide-react';

interface GlucoseVariabilityCardProps {
  variability: GlucoseVariability;
}

export const GlucoseVariabilityCard: FC<GlucoseVariabilityCardProps> = ({ variability }) => {
  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-3">
          <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide flex items-center gap-1.5">
            <span>Glucose Variability</span>
            <Info className="w-3.5 h-3.5 text-slate-400 cursor-pointer" />
          </h3>
          <span className="text-[10px] text-slate-500 font-medium">TIR Consensus 2024</span>
        </div>

        {/* 3 Metric Glance Columns */}
        <div className="grid grid-cols-3 gap-2 text-center py-1 mb-4">
          <div className="p-2 rounded bg-slate-50 border border-slate-100">
            <p className="text-[10px] text-slate-500 uppercase font-semibold">Mean Glucose</p>
            <p className="text-lg font-black text-slate-900 tabular-nums">
              {variability.meanGlucose}
            </p>
            <p className="text-[9px] text-slate-400">mg/dL</p>
          </div>

          <div className="p-2 rounded bg-rose-50/70 border border-rose-100">
            <p className="text-[10px] text-rose-700 uppercase font-semibold">Variability (CV)</p>
            <p className="text-lg font-black text-rose-700 tabular-nums">
              {variability.cvPercent}%
            </p>
            <p className="text-[9px] font-bold text-rose-600">(High)</p>
          </div>

          <div className="p-2 rounded bg-amber-50/70 border border-amber-100">
            <p className="text-[10px] text-amber-700 uppercase font-semibold">Time In Range</p>
            <p className="text-lg font-black text-amber-700 tabular-nums">
              {variability.tirPercent}%
            </p>
            <p className="text-[9px] text-slate-400">Target &gt; 70%</p>
          </div>
        </div>

        {/* Horizontal Stacked TIR Bar */}
        <div className="space-y-1.5">
          <div className="h-5 w-full rounded-md overflow-hidden flex shadow-xs font-bold text-[10px] text-white">
            <div
              style={{ width: `${variability.inRangePercent}%` }}
              className="bg-emerald-500 flex items-center justify-center transition-all"
              title={`In Range (70-180 mg/dL): ${variability.inRangePercent}%`}
            >
              {variability.inRangePercent}%
            </div>
            <div
              style={{ width: `${variability.highPercent}%` }}
              className="bg-amber-500 flex items-center justify-center transition-all"
              title={`High (>180 mg/dL): ${variability.highPercent}%`}
            >
              {variability.highPercent}%
            </div>
            <div
              style={{ width: `${variability.lowPercent}%` }}
              className="bg-rose-500 flex items-center justify-center transition-all"
              title={`Low (<70 mg/dL): ${variability.lowPercent}%`}
            >
              {variability.lowPercent}%
            </div>
          </div>

          {/* Legend */}
          <div className="flex items-center justify-between text-[10px] pt-1 text-slate-600 font-medium">
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-xs bg-emerald-500 inline-block" />
              In Range (70-180)
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-xs bg-amber-500 inline-block" />
              High (&gt;180)
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-xs bg-rose-500 inline-block" />
              Low (&lt;70)
            </span>
          </div>
        </div>
      </div>

      <div className="mt-3 pt-2 border-t border-slate-100 text-[10px] text-rose-700 font-semibold text-center">
        ⚠ CV &gt; 36% signals unstable glucose and hypoglycemia vulnerability
      </div>
    </div>
  );
};
