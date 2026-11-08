import { type FC } from 'react';
import type { KeyRiskIndicator } from './types';
import {
  TrendingUp,
  Pill,
  Droplet,
  Activity,
  AlertTriangle,
  Heart,
  ArrowUpRight,
  ArrowDownRight,
} from 'lucide-react';

interface KeyRiskCardsGridProps {
  indicators: KeyRiskIndicator[];
}

export const KeyRiskCardsGrid: FC<KeyRiskCardsGridProps> = ({ indicators }) => {
  const getIcon = (name: KeyRiskIndicator['iconName']) => {
    switch (name) {
      case 'trending-up':
        return <TrendingUp className="w-4 h-4 text-rose-600" />;
      case 'pill':
        return <Pill className="w-4 h-4 text-rose-600" />;
      case 'droplet':
        return <Droplet className="w-4 h-4 text-emerald-600" />;
      case 'activity':
        return <Activity className="w-4 h-4 text-rose-600" />;
      case 'alert-triangle':
        return <AlertTriangle className="w-4 h-4 text-amber-600" />;
      case 'heart':
        return <Heart className="w-4 h-4 text-amber-600" />;
      default:
        return <Activity className="w-4 h-4 text-slate-600" />;
    }
  };

  const getSeverityBadgeClass = (sev: KeyRiskIndicator['severity']) => {
    switch (sev) {
      case 'High':
        return 'bg-rose-100 text-rose-800 border-rose-200';
      case 'Moderate':
        return 'bg-amber-100 text-amber-800 border-amber-200';
      case 'Low':
        return 'bg-emerald-100 text-emerald-800 border-emerald-200';
    }
  };

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-3">
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
          Key Risk Indicators
        </h3>
        <span className="text-[10px] text-slate-500 font-medium">Multi-Horizon Decomposition</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
        {indicators.map((kri) => (
          <div
            key={kri.id}
            className="p-2.5 rounded-lg border border-slate-200/80 bg-slate-50/70 hover:bg-slate-50 transition-colors flex flex-col justify-between"
          >
            <div>
              <div className="flex items-start justify-between gap-1 mb-1.5">
                <div className="w-7 h-7 rounded-md bg-white border border-slate-200/80 flex items-center justify-center shrink-0 shadow-2xs">
                  {getIcon(kri.iconName)}
                </div>
                <span
                  className={`text-[10px] font-bold px-1.5 py-0.5 rounded border ${getSeverityBadgeClass(
                    kri.severity
                  )}`}
                >
                  {kri.severity}
                </span>
              </div>

              <h4 className="text-[11px] font-bold text-slate-800 leading-snug">
                {kri.title}
              </h4>
              <p className="text-[10px] text-slate-500">({kri.timeframe})</p>
            </div>

            <div className="mt-2.5 pt-2 border-t border-slate-200/60 flex items-baseline justify-between">
              <span className="text-lg font-black text-slate-900 tabular-nums">
                {kri.percentage}%
              </span>

              <div
                className={`flex items-center text-[10px] font-bold ${
                  kri.deltaDirection === 'up'
                    ? kri.severity === 'Low'
                      ? 'text-emerald-700'
                      : 'text-rose-600'
                    : 'text-emerald-600'
                }`}
              >
                {kri.deltaDirection === 'up' ? (
                  <ArrowUpRight className="w-3 h-3" />
                ) : (
                  <ArrowDownRight className="w-3 h-3" />
                )}
                <span>{kri.deltaText}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
