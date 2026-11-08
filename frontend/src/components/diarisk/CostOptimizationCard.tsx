import { type FC } from 'react';
import type { CostOptimizationMetrics } from './types';
import { IndianRupee, TrendingDown, ShieldCheck } from 'lucide-react';

interface CostOptimizationCardProps {
  cost: CostOptimizationMetrics;
}

export const CostOptimizationCard: FC<CostOptimizationCardProps> = ({ cost }) => {
  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-3">
          <div className="flex items-center gap-2">
            <IndianRupee className="w-4 h-4 text-emerald-600" />
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
              Out-of-Pocket Cost & Generic (Jan Aushadhi) Optimization
            </h3>
            <span className="text-[10px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2 py-0.5 rounded font-mono font-bold">
              Superpower #7
            </span>
          </div>
          <span className="text-[10px] text-slate-500 font-medium">India B2B Affordability Engine</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
          {/* Box 1: Current Branded Spend */}
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200/70 text-center">
            <p className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">
              Current Branded Regimen
            </p>
            <p className="text-xl font-black text-slate-900 tabular-nums mt-0.5">
              ₹{cost.currentMonthlyBrandedInr}
            </p>
            <p className="text-[10px] text-slate-400">per month (Out-of-Pocket)</p>
          </div>

          {/* Box 2: Jan Aushadhi Generic Potential */}
          <div className="p-3 rounded-lg bg-emerald-50/70 border border-emerald-200 text-center">
            <p className="text-[10px] font-bold text-emerald-800 uppercase tracking-wider">
              Jan Aushadhi Generic Equivalent
            </p>
            <p className="text-xl font-black text-emerald-700 tabular-nums mt-0.5">
              ₹{cost.genericJanAushadhiInr}
            </p>
            <div className="flex items-center justify-center gap-1 text-[10px] font-bold text-emerald-700 mt-0.5">
              <TrendingDown className="w-3 h-3" />
              <span>Save ₹{cost.monthlySavingsInr}/mo (-{cost.savingsPercentage}%)</span>
            </div>
          </div>

          {/* Box 3: Prevented Hospitalization Impact */}
          <div className="p-3 rounded-lg bg-blue-50/70 border border-blue-200 text-center">
            <p className="text-[10px] font-bold text-blue-800 uppercase tracking-wider">
              Emergency Cost Avoided
            </p>
            <p className="text-xl font-black text-blue-900 tabular-nums mt-0.5">
              ₹{cost.estimatedHospitalizationPreventedInr.toLocaleString('en-IN')}
            </p>
            <p className="text-[10px] text-blue-600 mt-0.5">Prevented DKA / Cardiac admission</p>
          </div>
        </div>
      </div>

      <div className="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between text-[10px] text-slate-500">
        <span className="flex items-center gap-1 text-slate-600">
          <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
          <span>Equivalent Active Molecules: Metformin ER + Glimepiride + Empagliflozin</span>
        </span>
        <span className="text-emerald-700 font-semibold">100% Bioequivalence Assured</span>
      </div>
    </div>
  );
};
