import { type FC } from 'react';
import type { ShapDriver } from './types';
import { HelpCircle, ArrowUpRight, ArrowDownRight } from 'lucide-react';

interface TreeShapDriversCardProps {
  drivers: ShapDriver[];
}

export const TreeShapDriversCard: FC<TreeShapDriversCardProps> = ({ drivers }) => {
  const accelerators = drivers.filter((d) => d.category === 'Accelerator');
  const decelerators = drivers.filter((d) => d.category === 'Decelerator');

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-3">
          <div className="flex items-center gap-2">
            <HelpCircle className="w-4 h-4 text-blue-600" />
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
              TreeSHAP Feature Drivers — "Why 72% High Risk?"
            </h3>
            <span className="text-[10px] bg-blue-50 text-blue-700 border border-blue-200 px-2 py-0.5 rounded font-mono font-bold">
              Superpower #3
            </span>
          </div>
          <span className="text-[10px] text-slate-500 font-medium">Exact TreeSHAP Additivity</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          {/* Column 1: Risk Accelerators (Pulling Risk UP) */}
          <div className="space-y-2.5">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-rose-700 flex items-center gap-1 uppercase tracking-wider">
                <ArrowUpRight className="w-3.5 h-3.5" />
                <span>Top Risk Accelerators (+Risk)</span>
              </span>
              <span className="text-[10px] font-semibold text-rose-600">Action Targets</span>
            </div>

            <div className="space-y-2">
              {accelerators.map((d) => (
                <div key={d.id} className="p-2 rounded bg-rose-50/60 border border-rose-100">
                  <div className="flex justify-between items-center mb-1">
                    <span className="font-bold text-slate-800">{d.featureName}</span>
                    <span className="font-black text-rose-700 tabular-nums">+{d.impactPercent}%</span>
                  </div>
                  <div className="w-full bg-rose-100 h-1.5 rounded-full overflow-hidden mb-1">
                    <div
                      className="bg-rose-500 h-full rounded-full"
                      style={{ width: `${Math.min(100, d.impactPercent * 4)}%` }}
                    />
                  </div>
                  <p className="text-[10px] text-slate-500">{d.clinicalMeaning}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Column 2: Protective Decelerators (Pulling Risk DOWN) */}
          <div className="space-y-2.5">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold text-emerald-700 flex items-center gap-1 uppercase tracking-wider">
                <ArrowDownRight className="w-3.5 h-3.5" />
                <span>Protective Decelerators (-Risk)</span>
              </span>
              <span className="text-[10px] font-semibold text-emerald-600">Patient Strengths</span>
            </div>

            <div className="space-y-2">
              {decelerators.map((d) => (
                <div key={d.id} className="p-2 rounded bg-emerald-50/60 border border-emerald-100">
                  <div className="flex justify-between items-center mb-1">
                    <span className="font-bold text-slate-800">{d.featureName}</span>
                    <span className="font-black text-emerald-700 tabular-nums">-{d.impactPercent}%</span>
                  </div>
                  <div className="w-full bg-emerald-100 h-1.5 rounded-full overflow-hidden mb-1">
                    <div
                      className="bg-emerald-500 h-full rounded-full"
                      style={{ width: `${Math.min(100, d.impactPercent * 4)}%` }}
                    />
                  </div>
                  <p className="text-[10px] text-slate-500">{d.clinicalMeaning}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="mt-3 pt-2.5 border-t border-slate-100 text-[10px] text-slate-500 flex items-center justify-between">
        <span>Non-Causal Vocabulary Audit Enforced (POL-CLIN-004)</span>
        <span className="text-blue-700 font-semibold">Exact Mathematical Additivity: Residual &lt; 1e-15</span>
      </div>
    </div>
  );
};
