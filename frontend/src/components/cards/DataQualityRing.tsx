import React from 'react';
import { Database, ShieldCheck } from 'lucide-react';

interface DataQualityRingProps {
  score: number;
  completeness: number;
  freshness: number;
  regularity: number;
  signalQuality: number;
}

export const DataQualityRing: React.FC<DataQualityRingProps> = ({
  score,
  completeness,
  freshness,
  regularity,
  signalQuality,
}) => {
  // Circular gauge parameters
  const radius = 38;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  return (
    <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
          <Database className="w-4 h-4 text-emerald-600" />
          Data Trust &amp; Signal Readiness
        </h3>
        <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200">
          Ready for Prediction
        </span>
      </div>

      <div className="flex items-center gap-5 my-2">
        <div className="relative w-24 h-24 flex items-center justify-center shrink-0">
          <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
            <circle cx="50" cy="50" r={radius} fill="none" stroke="#f1f5f9" strokeWidth="9" />
            <circle
              cx="50"
              cy="50"
              r={radius}
              fill="none"
              stroke="#10b981"
              strokeWidth="9"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-xl font-extrabold text-slate-900 leading-none">{score}%</span>
            <span className="text-[10px] font-bold text-emerald-600 mt-0.5">Good</span>
          </div>
        </div>

        <div className="flex-1 space-y-1.5 text-xs">
          <div className="flex items-center justify-between">
            <span className="text-slate-500 font-medium">Data completeness</span>
            <span className="font-bold text-slate-800">{completeness}%</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-slate-500 font-medium">Signal freshness</span>
            <span className="font-bold text-slate-800">{freshness}%</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-slate-500 font-medium">Sampling regularity</span>
            <span className="font-bold text-slate-800">{regularity}%</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-slate-500 font-medium">Sensor signal quality</span>
            <span className="font-bold text-slate-800">{signalQuality}%</span>
          </div>
        </div>
      </div>
    </div>
  );
};
