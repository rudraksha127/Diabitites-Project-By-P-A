import React from 'react';

interface RiskGaugeProps {
  score: number;
  category: 'High' | 'Moderate' | 'Low';
  horizonDays?: number;
  confidence?: number;
}

export const RiskGauge: React.FC<RiskGaugeProps> = ({
  score,
  category,
  horizonDays = 14,
  confidence = 0.81,
}) => {
  // Angle: -180 to 0 degrees for half-circle speedometer
  const clamped = Math.min(Math.max(score, 0), 100);
  const angle = -180 + (clamped / 100) * 180;

  const categoryColor =
    category === 'High'
      ? 'text-rose-600 bg-rose-50 border-rose-200'
      : category === 'Moderate'
      ? 'text-amber-600 bg-amber-50 border-amber-200'
      : 'text-emerald-600 bg-emerald-50 border-emerald-200';

  return (
    <div className="flex flex-col items-center">
      <div className="relative w-48 h-28 flex items-end justify-center">
        {/* SVG Half-Ring Gauge */}
        <svg viewBox="0 0 100 55" className="w-full h-full overflow-visible">
          {/* Background Arc */}
          <path
            d="M 10 50 A 40 40 0 0 1 90 50"
            fill="none"
            stroke="#e2e8f0"
            strokeWidth="8"
            strokeLinecap="round"
          />
          {/* Low Risk Arc Segment (Green) */}
          <path
            d="M 10 50 A 40 40 0 0 1 35 15"
            fill="none"
            stroke="#10b981"
            strokeWidth="8"
            strokeLinecap="round"
          />
          {/* Moderate Risk Arc Segment (Amber) */}
          <path
            d="M 35 15 A 40 40 0 0 1 65 15"
            fill="none"
            stroke="#f59e0b"
            strokeWidth="8"
          />
          {/* High Risk Arc Segment (Rose) */}
          <path
            d="M 65 15 A 40 40 0 0 1 90 50"
            fill="none"
            stroke="#ef4444"
            strokeWidth="8"
            strokeLinecap="round"
          />
          {/* Needle Indicator */}
          <g transform={`rotate(${angle} 50 50)`}>
            <line x1="50" y1="50" x2="16" y2="50" stroke="#0f172a" strokeWidth="2.5" strokeLinecap="round" />
            <circle cx="50" cy="50" r="4" fill="#0f172a" />
          </g>
        </svg>

        {/* Center Percentage Value */}
        <div className="absolute bottom-0 flex flex-col items-center">
          <span className="text-2xl font-extrabold text-slate-900 leading-none">{clamped}%</span>
        </div>
      </div>

      <div className="mt-2 flex items-center gap-2">
        <span className={`text-xs font-bold px-2.5 py-0.5 rounded-full border ${categoryColor}`}>
          {category} Risk
        </span>
      </div>

      <div className="mt-3 grid grid-cols-2 gap-3 w-full border-t border-slate-100 pt-3 text-xs text-center">
        <div>
          <span className="text-[10px] text-slate-400 font-semibold uppercase">Prediction Horizon</span>
          <p className="font-bold text-slate-800">{horizonDays} Days</p>
        </div>
        <div>
          <span className="text-[10px] text-slate-400 font-semibold uppercase">Model Confidence</span>
          <p className="font-bold text-blue-600">{confidence.toFixed(2)} (High)</p>
        </div>
      </div>
    </div>
  );
};
