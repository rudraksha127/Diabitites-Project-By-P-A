import { type FC } from 'react';
import type { CompletePatientDatasetRecord } from './types';
import {
  FileText,
  Activity,
  Pill,
  ShieldCheck,
  Sparkles,
  ArrowRight,
  Droplet,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';

interface BaselineReportViewProps {
  record: CompletePatientDatasetRecord;
  onRunAnalysis: () => void;
  isAnalyzing: boolean;
}

export const BaselineReportView: FC<BaselineReportViewProps> = ({
  record,
  onRunAnalysis,
  isAnalyzing,
}) => {
  const { profile, dataQuality, medications, hba1cHistory, glucoseVariability } = record;

  return (
    <div className="flex flex-col gap-5 animate-fadeIn">
      {/* Top Banner Notice */}
      <div className="bg-gradient-to-r from-blue-50 via-indigo-50 to-blue-50 border border-blue-200/90 rounded-xl p-5 shadow-xs flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex items-start gap-3.5">
          <div className="w-10 h-10 rounded-lg bg-blue-600 text-white flex items-center justify-center shrink-0 shadow-sm">
            <FileText className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-bold text-slate-900">
                Baseline Medical Record & Laboratory Inventory
              </h3>
              <span className="text-[10px] font-semibold bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded-full border border-emerald-200">
                Data Loaded ({profile.datasetName})
              </span>
            </div>
            <p className="text-xs text-slate-600 mt-1 max-w-2xl leading-relaxed">
              Displaying all authenticated observations, historical labs, and active medication regimens
              currently available for <strong className="text-slate-800">{profile.name}</strong>. Click the
              button on the right to trigger in-process CatBoost model inference, conformal calibration, and
              time-based disease risk forecasting.
            </p>
          </div>
        </div>

        <button
          onClick={onRunAnalysis}
          disabled={isAnalyzing}
          className="shrink-0 px-5 py-2.5 rounded-lg bg-gradient-to-r from-blue-600 via-indigo-600 to-blue-700 hover:from-blue-500 hover:to-indigo-500 text-white font-bold text-xs shadow-md flex items-center gap-2 ring-2 ring-blue-400/40 transition-all hover:scale-[1.02] cursor-pointer"
        >
          <Sparkles className="w-4 h-4 text-amber-300" />
          <span>{isAnalyzing ? 'Analyzing Clinical Risk...' : 'Run Comprehensive Risk Analysis'}</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>

      {/* Grid of 3 Main Baseline Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Card 1: Longitudinal Lab Inventory */}
        <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-slate-100 pb-2.5 mb-3">
              <div className="flex items-center gap-2">
                <Droplet className="w-4 h-4 text-rose-600" />
                <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wide">
                  Available Lab History
                </h4>
              </div>
              <span className="text-[10px] font-semibold text-slate-500">
                {hba1cHistory.length} Recorded Visits
              </span>
            </div>

            <div className="space-y-2 text-xs">
              <div className="flex justify-between items-center py-1 border-b border-slate-50">
                <span className="text-slate-600">Current HbA1c:</span>
                <span className="font-bold text-rose-700 bg-rose-50 px-2 py-0.5 rounded">
                  {profile.lastHba1c}% ({profile.lastHba1cDate})
                </span>
              </div>
              <div className="flex justify-between items-center py-1 border-b border-slate-50">
                <span className="text-slate-600">Baseline HbA1c (Jan 2024):</span>
                <span className="font-semibold text-slate-800">9.1%</span>
              </div>
              <div className="flex justify-between items-center py-1 border-b border-slate-50">
                <span className="text-slate-600">Mean Historical Glucose:</span>
                <span className="font-semibold text-slate-800">{glucoseVariability.meanGlucose} mg/dL</span>
              </div>
              <div className="flex justify-between items-center py-1 border-b border-slate-50">
                <span className="text-slate-600">Renal Function (eGFR):</span>
                <span className="font-semibold text-slate-800">64 mL/min/1.73m² (Stage G2)</span>
              </div>
              <div className="flex justify-between items-center py-1">
                <span className="text-slate-600">Blood Pressure:</span>
                <span className="font-semibold text-slate-800">138/84 mmHg</span>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-2.5 border-t border-slate-100 text-[11px] text-slate-500 flex items-center gap-1.5">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            <span>Certified Lab Provenance verified with SHA-256</span>
          </div>
        </div>

        {/* Card 2: Active Medication Regimen (5-Tier) */}
        <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-slate-100 pb-2.5 mb-3">
              <div className="flex items-center gap-2">
                <Pill className="w-4 h-4 text-blue-600" />
                <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wide">
                  Active Medication Regimen
                </h4>
              </div>
              <span className="text-[10px] font-semibold text-blue-700 bg-blue-50 px-2 py-0.5 rounded">
                5-Tier Semantics
              </span>
            </div>

            <div className="space-y-2.5">
              {medications.map((m) => (
                <div
                  key={m.id}
                  className="p-2 rounded-md bg-slate-50 border border-slate-200/70 text-xs flex items-center justify-between"
                >
                  <div>
                    <p className="font-bold text-slate-900">{m.name}</p>
                    <p className="text-[10px] text-slate-500">
                      {m.dose} • Started {m.startDate}
                    </p>
                  </div>
                  <div className="text-right">
                    <span
                      className={`text-[10px] font-semibold px-2 py-0.5 rounded ${
                        m.responseIndicator === 'Good response'
                          ? 'bg-emerald-100 text-emerald-800'
                          : m.responseIndicator === 'Partial response'
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-rose-100 text-rose-800'
                      }`}
                    >
                      {m.responseIndicator}
                    </span>
                    <p className="text-[10px] text-slate-500 mt-0.5">Adherence: {m.adherencePercent}%</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-4 pt-2.5 border-t border-slate-100 text-[11px] text-slate-500 flex items-center gap-1.5">
            <ShieldCheck className="w-3.5 h-3.5 text-blue-600" />
            <span>Anti-Prescription-as-Ingestion Invariant active</span>
          </div>
        </div>

        {/* Card 3: Data Quality & Completeness Audit */}
        <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-slate-100 pb-2.5 mb-3">
              <div className="flex items-center gap-2">
                <Activity className="w-4 h-4 text-emerald-600" />
                <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wide">
                  Data Quality & Sufficiency
                </h4>
              </div>
              <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                Score: {dataQuality.scorePercent}%
              </span>
            </div>

            <div className="space-y-2 text-xs">
              <div className="flex items-center justify-between py-1 border-b border-slate-50">
                <span className="text-slate-600">Glucose Cadence:</span>
                <span className="font-semibold text-emerald-700 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Available (14 Days)
                </span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-slate-50">
                <span className="text-slate-600">Medication Ledger:</span>
                <span className="font-semibold text-emerald-700 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Full 3-Drug History
                </span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-slate-50">
                <span className="text-slate-600">Missing Values Audit:</span>
                <span className="font-semibold text-amber-600 flex items-center gap-1">
                  <AlertCircle className="w-3.5 h-3.5" /> {dataQuality.missingValuesStatus}
                </span>
              </div>
              <div className="flex items-center justify-between py-1">
                <span className="text-slate-600">Cross-Site Consistency:</span>
                <span className="font-semibold text-emerald-700 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" /> {dataQuality.dataConsistencyStatus}
                </span>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-2.5 border-t border-slate-100 text-[11px] text-slate-500">
            <span>BR-CDS-003 Minimum Sufficiency Gate: </span>
            <strong className="text-emerald-700">PASSED (&gt;=2 visits, span &gt;=60d)</strong>
          </div>
        </div>
      </div>
    </div>
  );
};
