import { type FC } from 'react';
import type { DataQuality } from './types';
import { CheckCircle2, AlertCircle } from 'lucide-react';

interface DataQualityDonutProps {
  dataQuality: DataQuality;
}

export const DataQualityDonut: FC<DataQualityDonutProps> = ({ dataQuality }) => {
  const percentage = dataQuality.scorePercent;
  // SVG Donut geometry
  const radius = 38;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (percentage / 100) * circumference;

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide mb-2">
          Data Quality Indicator
        </h3>

        <div className="flex flex-col sm:flex-row items-center gap-4 my-1">
          {/* Circular Donut Progress Ring */}
          <div className="relative w-24 h-24 shrink-0 flex items-center justify-center">
            <svg className="w-full h-full -rotate-90">
              <circle
                cx="48"
                cy="48"
                r={radius}
                fill="none"
                stroke="#f1f5f9"
                strokeWidth="8"
              />
              <circle
                cx="48"
                cy="48"
                r={radius}
                fill="none"
                stroke="#10b981"
                strokeWidth="8"
                strokeDasharray={circumference}
                strokeDashoffset={strokeDashoffset}
                strokeLinecap="round"
                className="transition-all duration-1000 ease-out"
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
              <span className="text-xl font-black text-slate-900 tabular-nums">
                {percentage}%
              </span>
              <span className="text-[10px] font-bold text-emerald-600 uppercase">
                {dataQuality.label}
              </span>
            </div>
          </div>

          {/* Checklist Audit */}
          <div className="space-y-1.5 text-[11px] w-full">
            <div className="flex items-center justify-between">
              <span className="flex items-center gap-1.5 text-slate-600">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                <span>Recent glucose data</span>
              </span>
              <span className="font-semibold text-emerald-700">Available</span>
            </div>

            <div className="flex items-center justify-between">
              <span className="flex items-center gap-1.5 text-slate-600">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                <span>Medication data</span>
              </span>
              <span className="font-semibold text-emerald-700">Available</span>
            </div>

            <div className="flex items-center justify-between">
              <span className="flex items-center gap-1.5 text-slate-600">
                <AlertCircle className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                <span>Missing values</span>
              </span>
              <span className="font-semibold text-amber-600">{dataQuality.missingValuesStatus}</span>
            </div>

            <div className="flex items-center justify-between">
              <span className="flex items-center gap-1.5 text-slate-600">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                <span>Data consistency</span>
              </span>
              <span className="font-semibold text-emerald-700">{dataQuality.dataConsistencyStatus}</span>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-2 pt-2 border-t border-slate-100 text-[10px] text-slate-500 text-center">
        Statistical Reliability & Coverage: <strong className="text-slate-800">91.6% (Conformal α=0.10)</strong>
      </div>
    </div>
  );
};
