import { type FC } from 'react';
import type { RiskOverview } from './types';
import { AlertCircle } from 'lucide-react';

interface OverallRiskGaugeProps {
  risk: RiskOverview;
}

export const OverallRiskGauge: FC<OverallRiskGaugeProps> = ({ risk }) => {
  // Semi-circle gauge geometry
  // Angle spans from -180 deg (left) to 0 deg (right), total 180 degrees
  // 72% maps to: -180 + (0.72 * 180) = -50.4 degrees
  const percentage = risk.overallRiskPercent;
  const needleAngle = -180 + (percentage / 100) * 180;

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide mb-2">
          Overall Diabetes Risk
        </h3>

        {/* SVG Semi-Circular Speedometer Gauge */}
        <div className="relative w-full max-w-[240px] mx-auto flex flex-col items-center">
          <svg viewBox="0 0 200 115" className="w-full overflow-visible">
            <defs>
              <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#10b981" />   {/* Green */}
                <stop offset="45%" stopColor="#f59e0b" />  {/* Amber */}
                <stop offset="75%" stopColor="#ef4444" />  {/* Red */}
                <stop offset="100%" stopColor="#b91c1c" /> {/* Deep Red */}
              </linearGradient>
            </defs>

            {/* Gauge Background Track */}
            <path
              d="M 20 100 A 80 80 0 0 1 180 100"
              fill="none"
              stroke="#f1f5f9"
              strokeWidth="16"
              strokeLinecap="round"
            />

            {/* Gauge Colored Arc */}
            <path
              d="M 20 100 A 80 80 0 0 1 180 100"
              fill="none"
              stroke="url(#gaugeGradient)"
              strokeWidth="16"
              strokeLinecap="round"
            />

            {/* Needle Pivot & Needle */}
            <g transform={`translate(100, 100) rotate(${needleAngle})`}>
              <polygon points="-3,-10 3,-10 1,-78 -1,-78" fill="#1e293b" />
              <circle cx="0" cy="0" r="7" fill="#1e293b" />
              <circle cx="0" cy="0" r="3" fill="#ffffff" />
            </g>
          </svg>

          {/* Central Percentage & Label */}
          <div className="text-center mt-[-10px]">
            <p className="text-xs font-bold text-rose-600 tracking-wide uppercase">
              {risk.riskCategory} Risk
            </p>
            <p className="text-3xl font-black text-slate-900 tabular-nums leading-none">
              {percentage}%
            </p>
            <p className="text-[11px] text-slate-500 mt-1">
              Probability of worsening control in next {risk.riskWindowDays} days
            </p>
          </div>
        </div>
      </div>

      {/* Warning Callout Box */}
      <div className="mt-3.5 p-2 rounded-md bg-rose-50 border border-rose-200/80 flex items-center gap-2 text-rose-800 text-[11px] font-semibold">
        <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
        <span>{risk.calloutText}</span>
      </div>
    </div>
  );
};
