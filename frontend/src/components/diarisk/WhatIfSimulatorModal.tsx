import { useState, type FC } from 'react';
import { Sliders, X, Check, ArrowRight } from 'lucide-react';

interface WhatIfSimulatorModalProps {
  isOpen: boolean;
  onClose: () => void;
  onApplySimulation: (newRisk30d: number, simulatedAdherence: number) => void;
}

export const WhatIfSimulatorModal: FC<WhatIfSimulatorModalProps> = ({
  isOpen,
  onClose,
  onApplySimulation,
}) => {
  // Simulator State
  const [adherence, setAdherence] = useState(90); // Baseline 70% -> simulated 90%
  const [empagliflozinDose, setEmpagliflozinDose] = useState<'10mg' | '25mg'>('25mg');
  const [postMealWalkMinutes, setPostMealWalkMinutes] = useState(20);
  const [carbsReduced, setCarbsReduced] = useState(true);

  if (!isOpen) return null;

  // Real-time counterfactual calculation based on clinical coefficients
  // Baseline Risk = 72%
  // Adherence bump: (adherence - 70) * 0.6% reduction
  // Empagliflozin 25mg: -8% reduction
  // Post-meal walk: (minutes / 10) * 3% reduction
  // Carbs reduction: -6% reduction
  const adherenceBonus = Math.max(0, (adherence - 70) * 0.7);
  const doseBonus = empagliflozinDose === '25mg' ? 8.5 : 0;
  const walkBonus = (postMealWalkMinutes / 10) * 3.5;
  const carbBonus = carbsReduced ? 6.0 : 0;

  const totalReduction = Math.min(48, Math.round(adherenceBonus + doseBonus + walkBonus + carbBonus));
  const simulatedRisk = Math.max(22, 72 - totalReduction);
  const simulatedHba1c = (8.2 - (totalReduction / 45) * 1.1).toFixed(1);

  const handleApply = () => {
    onApplySimulation(simulatedRisk, adherence);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/70 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-2xl border border-slate-200 w-full max-w-xl overflow-hidden animate-fadeIn">
        {/* Modal Header */}
        <div className="bg-gradient-to-r from-emerald-700 via-teal-700 to-slate-900 text-white px-5 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/20 border border-emerald-400/30 flex items-center justify-center">
              <Sliders className="w-4 h-4 text-emerald-300" />
            </div>
            <div>
              <h3 className="text-sm font-bold flex items-center gap-2">
                <span>Interactive What-If Simulator (Clinical Digital Twin)</span>
                <span className="text-[10px] bg-emerald-500/30 text-emerald-200 px-2 py-0.5 rounded font-mono">
                  Superpower #1
                </span>
              </h3>
              <p className="text-[11px] text-emerald-100/80">
                Simulate treatment adjustments and show patient immediate projected benefit
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="w-7 h-7 rounded-full bg-slate-800/50 hover:bg-slate-800 text-slate-300 hover:text-white flex items-center justify-center transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-5 space-y-5 text-xs">
          {/* Comparison Impact Callout Card */}
          <div className="bg-gradient-to-r from-emerald-50 to-teal-50 border border-emerald-200 rounded-lg p-3.5 flex items-center justify-between">
            <div>
              <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wide">
                Projected 30-Day Risk Reduction
              </span>
              <div className="flex items-baseline gap-2 mt-0.5">
                <span className="text-sm font-bold text-rose-600 line-through">72% High</span>
                <ArrowRight className="w-4 h-4 text-emerald-600" />
                <span className="text-2xl font-black text-emerald-700 tabular-nums">
                  {simulatedRisk}% Moderate
                </span>
                <span className="text-xs font-bold text-emerald-800 bg-emerald-100 px-2 py-0.5 rounded-full">
                  -{totalReduction}% Drop
                </span>
              </div>
            </div>

            <div className="text-right border-l border-emerald-200 pl-4">
              <p className="text-[10px] text-slate-500 uppercase font-semibold">Projected HbA1c</p>
              <p className="text-base font-black text-emerald-800 tabular-nums">
                {simulatedHba1c}%{' '}
                <span className="text-[10px] font-normal text-slate-500">(from 8.2%)</span>
              </p>
            </div>
          </div>

          {/* Slider Controls */}
          <div className="space-y-4">
            {/* Control 1: Medication Adherence */}
            <div className="space-y-1.5">
              <div className="flex justify-between items-center">
                <label className="font-bold text-slate-800">
                  Medication Adherence Goal (PDC)
                </label>
                <span className="font-black text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200 tabular-nums">
                  {adherence}% (Current: 70%)
                </span>
              </div>
              <input
                type="range"
                min="70"
                max="100"
                step="5"
                value={adherence}
                onChange={(e) => setAdherence(Number(e.target.value))}
                className="w-full accent-emerald-600 cursor-pointer h-2 bg-slate-200 rounded-lg"
              />
              <div className="flex justify-between text-[10px] text-slate-400">
                <span>70% (Baseline)</span>
                <span>80% (Clinical Threshold)</span>
                <span>100% (Optimal)</span>
              </div>
            </div>

            {/* Control 2: Empagliflozin Dose */}
            <div className="space-y-1.5">
              <label className="font-bold text-slate-800">
                SGLT2i Titration (Empagliflozin)
              </label>
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setEmpagliflozinDose('10mg')}
                  className={`py-2 px-3 rounded-md font-semibold text-xs border transition-all text-center ${
                    empagliflozinDose === '10mg'
                      ? 'bg-blue-600 text-white border-blue-700 shadow-xs'
                      : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                  }`}
                >
                  Current 10 mg / day
                </button>
                <button
                  type="button"
                  onClick={() => setEmpagliflozinDose('25mg')}
                  className={`py-2 px-3 rounded-md font-semibold text-xs border transition-all text-center ${
                    empagliflozinDose === '25mg'
                      ? 'bg-emerald-600 text-white border-emerald-700 shadow-xs'
                      : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                  }`}
                >
                  Titrate to 25 mg / day (+8.5% benefit)
                </button>
              </div>
            </div>

            {/* Control 3: Post-Meal Walking */}
            <div className="space-y-1.5">
              <div className="flex justify-between items-center">
                <label className="font-bold text-slate-800">
                  Post-Dinner Brisk Walking
                </label>
                <span className="font-bold text-slate-700 tabular-nums">
                  {postMealWalkMinutes} Minutes
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="45"
                step="5"
                value={postMealWalkMinutes}
                onChange={(e) => setPostMealWalkMinutes(Number(e.target.value))}
                className="w-full accent-teal-600 cursor-pointer h-2 bg-slate-200 rounded-lg"
              />
              <div className="flex justify-between text-[10px] text-slate-400">
                <span>0 min (Sedentary)</span>
                <span>20 min (Blunts Evening Spike)</span>
                <span>45 min (Max Benefit)</span>
              </div>
            </div>

            {/* Control 4: Carb Reduction Toggle */}
            <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-200">
              <div>
                <p className="font-bold text-slate-800">Dinner Carb Portion Control</p>
                <p className="text-[10px] text-slate-500">
                  Limit dinner to 1 roti / 0.5 cup rice + double dal/sabzi
                </p>
              </div>
              <input
                type="checkbox"
                checked={carbsReduced}
                onChange={(e) => setCarbsReduced(e.target.checked)}
                className="w-4 h-4 accent-emerald-600 cursor-pointer"
              />
            </div>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="bg-slate-50 px-5 py-3 border-t border-slate-200 flex items-center justify-between">
          <button
            onClick={onClose}
            className="px-3.5 py-1.5 rounded-md font-semibold text-xs text-slate-600 hover:text-slate-900 transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleApply}
            className="px-4 py-2 rounded-md font-bold text-xs bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm flex items-center gap-1.5 transition-all"
          >
            <Check className="w-4 h-4" />
            <span>Apply Simulation to Forecast Curve</span>
          </button>
        </div>
      </div>
    </div>
  );
};
