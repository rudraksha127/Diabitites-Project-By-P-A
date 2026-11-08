import { type FC } from 'react';
import type { OrganComplication } from './types';
import { ShieldAlert, Heart, Eye, Activity, Footprints, Clock } from 'lucide-react';

interface MultiOrganComplicationsCardProps {
  complications: OrganComplication[];
}

export const MultiOrganComplicationsCard: FC<MultiOrganComplicationsCardProps> = ({
  complications,
}) => {
  const getOrganIcon = (icon: OrganComplication['icon']) => {
    switch (icon) {
      case 'kidney':
        return <Activity className="w-4 h-4 text-rose-600" />;
      case 'eye':
        return <Eye className="w-4 h-4 text-purple-600" />;
      case 'heart':
        return <Heart className="w-4 h-4 text-rose-600" />;
      case 'foot':
        return <Footprints className="w-4 h-4 text-amber-600" />;
      case 'liver':
        return <Activity className="w-4 h-4 text-indigo-600" />;
      default:
        return <Activity className="w-4 h-4 text-slate-600" />;
    }
  };

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-3">
          <div className="flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-rose-600" />
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
              Multi-Organ Complication Progression Roadmap (Time-Resolved Bimariyan)
            </h3>
            <span className="text-[10px] bg-purple-50 text-purple-700 border border-purple-200 px-2 py-0.5 rounded font-mono font-bold">
              Superpower #2
            </span>
          </div>
          <span className="text-[10px] text-slate-500 font-medium">UKPDS / ADVANCE Risk Engine</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-100 text-[10px] text-slate-500 font-bold uppercase tracking-wider">
                <th className="pb-2">Organ System</th>
                <th className="pb-2">Clinical Condition</th>
                <th className="pb-2 text-center">Now</th>
                <th className="pb-2 text-center">6 Months</th>
                <th className="pb-2 text-center">1 Year</th>
                <th className="pb-2 text-center">3 Years</th>
                <th className="pb-2 text-center">Critical At Current Pace</th>
                <th className="pb-2 text-center">With Optimal Control</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {complications.map((org) => (
                <tr key={org.id} className="hover:bg-slate-50/80 transition-colors">
                  <td className="py-2.5 font-bold text-slate-900 flex items-center gap-2">
                    <span className="w-6 h-6 rounded-md bg-slate-100 flex items-center justify-center shrink-0">
                      {getOrganIcon(org.icon)}
                    </span>
                    <span>{org.organName}</span>
                  </td>
                  <td className="py-2.5">
                    <p className="font-semibold text-slate-800">{org.clinicalCondition}</p>
                    <p className="text-[10px] text-slate-400 max-w-xs truncate">{org.biomarkerTrajectory}</p>
                  </td>
                  <td className="py-2.5 text-center font-bold text-slate-800 tabular-nums">
                    {org.currentRiskPercent}%
                  </td>
                  <td className="py-2.5 text-center font-bold text-amber-700 tabular-nums">
                    {org.risk6Months}%
                  </td>
                  <td className="py-2.5 text-center font-bold text-amber-800 tabular-nums">
                    {org.risk1Year}%
                  </td>
                  <td className="py-2.5 text-center font-black text-rose-700 tabular-nums">
                    {org.risk3Years}%
                  </td>
                  <td className="py-2.5 text-center">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-rose-50 text-rose-700 border border-rose-200">
                      {org.criticalThresholdYearsCurrent} Years
                    </span>
                  </td>
                  <td className="py-2.5 text-center">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {org.criticalThresholdYearsOptimal} Years (+{(org.criticalThresholdYearsOptimal - org.criticalThresholdYearsCurrent).toFixed(1)}y)
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="mt-3 pt-2.5 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-[10px] text-slate-500">
        <div className="flex items-center gap-1.5 text-amber-800">
          <Clock className="w-3.5 h-3.5 text-amber-600 shrink-0" />
          <span>Optimal intervention adds up to <strong>+7.3 years</strong> before organ threshold decompensation.</span>
        </div>
        <span className="text-slate-400">Microvascular & Macrovascular Risk Projection</span>
      </div>
    </div>
  );
};
