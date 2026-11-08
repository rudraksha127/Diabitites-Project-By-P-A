import { type FC } from 'react';
import type { DatasetId } from './types';
import { Database, Sparkles, CheckCircle2 } from 'lucide-react';

interface DatasetSelectorBarProps {
  selectedDataset: DatasetId;
  onSelectDataset: (id: DatasetId) => void;
  isAnalyzed: boolean;
  onRunAnalysis: () => void;
  isAnalyzing: boolean;
}

export const DatasetSelectorBar: FC<DatasetSelectorBarProps> = ({
  selectedDataset,
  onSelectDataset,
  isAnalyzed,
  onRunAnalysis,
  isAnalyzing,
}) => {
  const DATASETS: { id: DatasetId; label: string; cohortType: string; badge: string }[] = [
    {
      id: 'SYNTH_INDIA_T2D',
      label: 'Mr. Rajesh Kumar (56y, M)',
      cohortType: 'Indian Outpatient T2D (ICMR/Apollo)',
      badge: 'Exact Screenshot Match',
    },
    {
      id: 'SHANGHAI_CGM',
      label: 'Ms. Sunita Patel (48y, F)',
      cohortType: 'Continuous Glucose Monitoring (CGM Sensor)',
      badge: 'High Frequency Track A',
    },
    {
      id: 'UCI_130_INPATIENT',
      label: 'Mr. Vikram Verma (64y, M)',
      cohortType: 'Hospital Inpatient Multi-Encounter EHR',
      badge: 'Acute Readmission Track B',
    },
  ];

  return (
    <div className="bg-gradient-to-r from-slate-900 via-slate-850 to-indigo-950 text-white rounded-lg p-3.5 border border-slate-800 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-3">
      {/* Left: Dataset Selector */}
      <div className="flex flex-col sm:flex-row sm:items-center gap-2.5">
        <div className="flex items-center gap-2">
          <Database className="w-4 h-4 text-blue-400" />
          <span className="text-xs font-bold text-slate-200">Select Dataset / Patient:</span>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {DATASETS.map((ds) => {
            const isSelected = selectedDataset === ds.id;
            return (
              <button
                key={ds.id}
                onClick={() => onSelectDataset(ds.id)}
                className={`text-xs px-3 py-1.5 rounded-md font-semibold transition-all flex items-center gap-1.5 ${
                  isSelected
                    ? 'bg-blue-600 text-white shadow-sm ring-2 ring-blue-400/40'
                    : 'bg-slate-800/80 hover:bg-slate-750 text-slate-300 border border-slate-700'
                }`}
              >
                {isSelected && <CheckCircle2 className="w-3.5 h-3.5 text-blue-200" />}
                <span>{ds.label}</span>
                <span
                  className={`text-[9px] px-1 py-0.5 rounded font-normal ${
                    isSelected ? 'bg-blue-700 text-blue-100' : 'bg-slate-700 text-slate-400'
                  }`}
                >
                  {ds.badge}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Right: Run Comprehensive Risk Analysis Action Button */}
      <div className="flex items-center gap-2">
        <button
          onClick={onRunAnalysis}
          disabled={isAnalyzing}
          className={`w-full sm:w-auto px-4 py-2 rounded-md font-bold text-xs flex items-center justify-center gap-2 transition-all shadow-md ${
            isAnalyzed
              ? 'bg-emerald-600 hover:bg-emerald-500 text-white ring-2 ring-emerald-400/50'
              : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white animate-pulse'
          } ${isAnalyzing ? 'opacity-70 cursor-not-allowed' : ''}`}
        >
          <Sparkles className="w-4 h-4 text-amber-300" />
          <span>
            {isAnalyzing
              ? 'Running CatBoost Inference Pipeline...'
              : isAnalyzed
              ? '⚡ Re-Analyze Risk Trajectory'
              : '⚡ Run Comprehensive Risk Analysis'}
          </span>
        </button>
      </div>
    </div>
  );
};
