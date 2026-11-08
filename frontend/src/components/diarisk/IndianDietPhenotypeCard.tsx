import { type FC } from 'react';
import type { IndianDietMetrics } from './types';
import { Utensils, Sparkles, Calendar } from 'lucide-react';

interface IndianDietPhenotypeCardProps {
  diet: IndianDietMetrics;
}

export const IndianDietPhenotypeCard: FC<IndianDietPhenotypeCardProps> = ({ diet }) => {
  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-3">
          <div className="flex items-center gap-2">
            <Utensils className="w-4 h-4 text-emerald-600" />
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
              Indian Diet & Seasonal Glycemic Phenotype
            </h3>
            <span className="text-[10px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2 py-0.5 rounded font-mono font-bold">
              Superpower #5
            </span>
          </div>
          <span className="text-[10px] text-slate-500 font-medium">India-First Nutritional Stratification</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          {/* Box 1: Staple Carb Spike Sensitivity */}
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200/70 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-1">
                <span className="font-bold text-slate-800">Carbohydrate Spike Sensitivity</span>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-rose-100 text-rose-800">
                  {diet.carbSensitivityCategory} Sensitivity
                </span>
              </div>
              <p className="text-[11px] text-slate-600 leading-relaxed mt-1">
                {diet.stapleExcursionNotice}
              </p>
            </div>

            <div className="mt-3 p-2 rounded bg-emerald-50/70 border border-emerald-200 text-emerald-900 text-[11px]">
              <span className="font-bold flex items-center gap-1 mb-0.5">
                <Sparkles className="w-3.5 h-3.5 text-emerald-600" />
                <span>Actionable Nutritional Tip:</span>
              </span>
              <span>{diet.practicalDietTip}</span>
            </div>
          </div>

          {/* Box 2: Festival / Seasonal Surge Early Warning */}
          <div className="p-3 rounded-lg bg-amber-50/60 border border-amber-200/70 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-1">
                <span className="font-bold text-amber-900 flex items-center gap-1.5">
                  <Calendar className="w-4 h-4 text-amber-600" />
                  <span>Upcoming Festive / Wedding Season</span>
                </span>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-200 text-amber-900">
                  Active Flag
                </span>
              </div>
              <p className="text-[11px] text-slate-700 leading-relaxed mt-1">
                Historical cohort analytics indicate an anticipated{' '}
                <strong className="text-rose-700">+{diet.festivalSpikeExpectedDelta}% HbA1c drift</strong>{' '}
                during the next 8 weeks due to sweets, social feasts, and disrupted sleep schedules.
              </p>
            </div>

            <div className="mt-3 pt-2 border-t border-amber-200 text-[10px] text-slate-600">
              Pre-emptive buffer: Schedule early SMBG review 4 weeks post-Diwali/festive cycle.
            </div>
          </div>
        </div>
      </div>

      <div className="mt-3 pt-2.5 border-t border-slate-100 text-[10px] text-slate-400">
        Culturally Calibrated Nutritional Machine Learning (Vegetarian / Non-Vegetarian staple models)
      </div>
    </div>
  );
};
