import React from 'react';
import { ShapDriver } from '@/types/clinical';
import { BrainCircuit } from 'lucide-react';

interface ShapDriversCardProps {
  drivers: ShapDriver[];
}

export const ShapDriversCard: React.FC<ShapDriversCardProps> = ({ drivers }) => {
  return (
    <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
          <BrainCircuit className="w-4 h-4 text-blue-600" />
          Feature Explanation (SHAP Attribution)
        </h3>
        <span className="text-[10px] font-semibold text-slate-400">TreeExplainer Model v2.1</span>
      </div>

      <div className="space-y-3.5">
        {drivers.map((d) => {
          const isRed = d.category === 'Accelerator';
          return (
            <div key={d.id} className="text-xs">
              <div className="flex items-center justify-between font-semibold text-slate-700 mb-1">
                <span>{d.featureName}</span>
                <span className={`font-bold ${isRed ? 'text-red-600' : 'text-emerald-600'}`}>
                  {d.impactPercent}%
                </span>
              </div>
              <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${
                    isRed ? 'bg-red-500' : 'bg-emerald-500'
                  }`}
                  style={{ width: `${Math.min(d.impactPercent * 2, 100)}%` }}
                />
              </div>
              <p className="text-[10px] text-slate-400 mt-1 italic">{d.clinicalMeaning}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
};
