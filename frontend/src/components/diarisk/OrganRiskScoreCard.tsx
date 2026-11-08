import { type FC } from 'react';
import type { OrganRiskScorecardData, OrganRiskScoreItem } from './types';
import { Heart, Activity, Eye, ShieldCheck } from 'lucide-react';

interface OrganRiskScoreCardProps {
  scorecard: OrganRiskScorecardData;
}

export const OrganRiskScoreCard: FC<OrganRiskScoreCardProps> = ({ scorecard }) => {
  const getIcon = (iconName: OrganRiskScoreItem['icon']) => {
    switch (iconName) {
      case 'heart':
        return <Heart className="w-3.5 h-3.5 text-rose-500" />;
      case 'kidney':
        return <Activity className="w-3.5 h-3.5 text-blue-500" />;
      case 'eye':
        return <Eye className="w-3.5 h-3.5 text-purple-500" />;
      default:
        return <Activity className="w-3.5 h-3.5 text-slate-500" />;
    }
  };

  const getLevelColor = (level: OrganRiskScoreItem['level']) => {
    switch (level) {
      case 'High':
        return 'text-rose-600 bg-rose-50 border-rose-200';
      case 'Moderate':
        return 'text-amber-700 bg-amber-50 border-amber-200';
      case 'Low':
        return 'text-emerald-700 bg-emerald-50 border-emerald-200';
    }
  };

  // Mini semi-circular gauge calculation
  // angle ranges from -180 to 0 degrees
  const getNeedleAngle = (gaugePercent: number) => {
    const clamped = Math.max(0, Math.min(100, gaugePercent));
    return -180 + (clamped / 100) * 180;
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200/90 shadow-[0_1px_3px_rgba(0,0,0,0.03)] p-4 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-3">
          <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
            Risk Score Card
          </h3>
          <span className="text-[10px] text-slate-400 font-mono">10-Yr Complication Engine</span>
        </div>

        <div className="space-y-3.5">
          {scorecard.scores.map((item, idx) => {
            const needleAngle = getNeedleAngle(item.gaugePercent);
            return (
              <div
                key={idx}
                className="flex items-center gap-3 p-2 rounded-lg bg-slate-50/60 border border-slate-200/60"
              >
                {/* Mini SVG Gauge */}
                <div className="relative w-16 h-10 shrink-0 flex items-center justify-center">
                  <svg viewBox="0 0 100 55" className="w-full h-full overflow-visible">
                    <defs>
                      <linearGradient id={`miniGaugeGrad-${idx}`} x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stopColor="#10b981" />
                        <stop offset="50%" stopColor="#f59e0b" />
                        <stop offset="100%" stopColor="#ef4444" />
                      </linearGradient>
                    </defs>

                    {/* Gauge Arc Track */}
                    <path
                      d="M 12 50 A 38 38 0 0 1 88 50"
                      fill="none"
                      stroke="#e2e8f0"
                      strokeWidth="9"
                      strokeLinecap="round"
                    />

                    {/* Gauge Colored Arc */}
                    <path
                      d="M 12 50 A 38 38 0 0 1 88 50"
                      fill="none"
                      stroke={`url(#miniGaugeGrad-${idx})`}
                      strokeWidth="9"
                      strokeLinecap="round"
                    />

                    {/* Needle */}
                    <g transform={`translate(50, 50) rotate(${needleAngle})`}>
                      <line x1="0" y1="0" x2="-35" y2="0" stroke="#1e293b" strokeWidth="2.5" strokeLinecap="round" />
                      <circle cx="0" cy="0" r="4.5" fill="#1e293b" />
                      <circle cx="0" cy="0" r="2" fill="#ffffff" />
                    </g>
                  </svg>
                  <div className="absolute -bottom-1 text-[8px] font-mono text-slate-400 flex justify-between w-full px-1">
                    <span>Low</span>
                    <span>High</span>
                  </div>
                </div>

                {/* Score Details */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-1">
                    <div className="flex items-center gap-1.5 min-w-0">
                      {getIcon(item.icon)}
                      <h4 className="text-xs font-bold text-slate-900 truncate">{item.name}</h4>
                    </div>
                    <span
                      className={`text-[9px] font-bold px-1.5 py-0.5 rounded border shrink-0 ${getLevelColor(
                        item.level
                      )}`}
                    >
                      {item.level}
                    </span>
                  </div>
                  <p className="text-[11px] font-semibold text-slate-700 mt-0.5">
                    {item.percentageOrStage}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Bottom Summary Callout */}
      <div className="mt-3.5 p-2 rounded-lg bg-blue-50/70 border border-blue-100 flex items-start gap-2 text-slate-700 text-[11px] leading-relaxed">
        <ShieldCheck className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
        <span className="font-medium text-slate-800">{scorecard.overallSummary}</span>
      </div>
    </div>
  );
};
