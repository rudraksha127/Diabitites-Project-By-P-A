import { type FC } from 'react';
import type { EarlyWarningAlert } from './types';
import { AlertTriangle, TrendingUp, Activity, Clock } from 'lucide-react';

interface EarlyWarningAlertsListProps {
  alerts: EarlyWarningAlert[];
  onViewAll?: () => void;
}

export const EarlyWarningAlertsList: FC<EarlyWarningAlertsListProps> = ({
  alerts,
  onViewAll,
}) => {
  const getIcon = (category: EarlyWarningAlert['category']) => {
    switch (category) {
      case 'Glycemic':
        return <TrendingUp className="w-4 h-4 text-rose-600" />;
      case 'Treatment':
        return <AlertTriangle className="w-4 h-4 text-amber-600" />;
      case 'Variability':
        return <Activity className="w-4 h-4 text-amber-600" />;
      case 'Adherence':
        return <Clock className="w-4 h-4 text-blue-600" />;
      default:
        return <AlertTriangle className="w-4 h-4 text-slate-500" />;
    }
  };

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-3">
          <div className="flex items-center gap-2">
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
              Early Warning Alerts
            </h3>
            <span className="w-4 h-4 rounded-full bg-rose-500 text-white text-[10px] font-bold flex items-center justify-center">
              {alerts.length}
            </span>
          </div>
          <button
            onClick={onViewAll}
            className="text-[11px] font-semibold text-blue-600 hover:text-blue-800 transition-colors"
          >
            View All
          </button>
        </div>

        <div className="space-y-2">
          {alerts.map((alt) => (
            <div
              key={alt.id}
              className="p-2.5 rounded-lg border border-slate-100 bg-slate-50/70 hover:bg-slate-50 transition-colors flex items-center justify-between gap-3 text-xs"
            >
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-md bg-white border border-slate-200 flex items-center justify-center shrink-0">
                  {getIcon(alt.category)}
                </div>
                <div>
                  <p className="font-semibold text-slate-800 leading-snug">{alt.title}</p>
                  <p className="text-[10px] text-slate-400">{alt.category} Invariant Surveillance</p>
                </div>
              </div>

              <div className="text-right shrink-0">
                <span
                  className={`text-[9.5px] font-bold px-1.5 py-0.5 rounded border inline-block ${
                    alt.severity === 'High'
                      ? 'bg-rose-50 text-rose-700 border-rose-200'
                      : 'bg-amber-50 text-amber-700 border-amber-200'
                  }`}
                >
                  {alt.severity}
                </span>
                <p className="text-[10px] text-slate-400 mt-0.5">{alt.date}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-3 pt-2 border-t border-slate-100 text-[10px] text-slate-500 flex items-center justify-between">
        <span>Continuous Non-Alarmist Surveillance</span>
        <span className="text-emerald-700 font-semibold">Zero-Alarm Fatigue Filter Active</span>
      </div>
    </div>
  );
};
