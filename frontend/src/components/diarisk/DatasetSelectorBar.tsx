import { useState, useRef, useEffect, type FC } from 'react';
import type { DatasetId, PatientSummaryItem } from './types';
import { PATIENT_ROSTER } from './mockData';
import {
  Sparkles,
  ChevronDown,
  User,
  FileText,
  Activity,
  Check,
  Search,
} from 'lucide-react';

interface DatasetSelectorBarProps {
  selectedPatientId: string;
  onSelectPatient: (patientId: string) => void;
  selectedDataset: DatasetId;
  isAnalyzed: boolean;
  onRunAnalysis: () => void;
  isAnalyzing: boolean;
  activeView: 'baseline' | 'analysis';
  onChangeView: (view: 'baseline' | 'analysis') => void;
}

export const DatasetSelectorBar: FC<DatasetSelectorBarProps> = ({
  selectedPatientId,
  onSelectPatient,
  selectedDataset,
  isAnalyzed,
  onRunAnalysis,
  isAnalyzing,
  activeView,
  onChangeView,
}) => {
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const [filterQuery, setFilterQuery] = useState('');
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Close dropdown on click outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const currentPatient =
    PATIENT_ROSTER.find((p) => p.id === selectedPatientId) ||
    PATIENT_ROSTER.find((p) => p.datasetId === selectedDataset) ||
    PATIENT_ROSTER[0];

  const filteredPatients = PATIENT_ROSTER.filter((p) => {
    const q = filterQuery.toLowerCase();
    return (
      p.name.toLowerCase().includes(q) ||
      p.uhid.toLowerCase().includes(q) ||
      p.diagnosis.toLowerCase().includes(q) ||
      p.datasetName.toLowerCase().includes(q)
    );
  });

  const getRiskBadgeColor = (category: 'High' | 'Moderate' | 'Low') => {
    switch (category) {
      case 'High':
        return 'bg-rose-500/20 text-rose-300 border-rose-500/30';
      case 'Moderate':
        return 'bg-amber-500/20 text-amber-300 border-amber-500/30';
      case 'Low':
        return 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30';
    }
  };

  const handlePatientChange = (patient: PatientSummaryItem) => {
    onSelectPatient(patient.id);
    setIsDropdownOpen(false);
  };

  return (
    <div className="bg-gradient-to-r from-slate-900 via-slate-850 to-indigo-950 text-white rounded-lg p-3 border border-slate-800 shadow-sm flex flex-col lg:flex-row lg:items-center justify-between gap-3">
      {/* Left: Patient Dropdown Selector */}
      <div className="flex flex-col sm:flex-row sm:items-center gap-2.5">
        <div className="flex items-center gap-2">
          <User className="w-4 h-4 text-blue-400" />
          <span className="text-xs font-bold text-slate-200 whitespace-nowrap">
            Select Dataset / Patient:
          </span>
        </div>

        {/* Interactive Custom Dropdown Menu with Popover */}
        <div className="relative" ref={dropdownRef}>
          <button
            type="button"
            onClick={() => setIsDropdownOpen(!isDropdownOpen)}
            className="flex items-center justify-between gap-2.5 px-3 py-1.5 bg-slate-800 hover:bg-slate-750 border border-slate-700 hover:border-blue-500/50 rounded-md transition-all text-left shadow-xs min-w-[260px] sm:min-w-[320px]"
            aria-expanded={isDropdownOpen}
          >
            <div className="flex items-center gap-2 min-w-0">
              <img
                src={currentPatient.avatarUrl}
                alt={currentPatient.name}
                className="w-6 h-6 rounded-full object-cover border border-blue-400/30 shrink-0"
              />
              <div className="min-w-0 truncate">
                <span className="text-xs font-bold text-slate-100 truncate block">
                  {currentPatient.name}
                </span>
                <span className="text-[10px] text-slate-400 truncate block">
                  {currentPatient.uhid} • {currentPatient.age}y, {currentPatient.gender} • HbA1c{' '}
                  {currentPatient.lastHba1c}%
                </span>
              </div>
            </div>

            <div className="flex items-center gap-1.5 shrink-0">
              <span
                className={`text-[10px] font-bold px-1.5 py-0.5 rounded border ${getRiskBadgeColor(
                  currentPatient.riskCategory
                )}`}
              >
                {currentPatient.overallRiskPercent}% {currentPatient.riskCategory}
              </span>
              <ChevronDown
                className={`w-3.5 h-3.5 text-slate-400 transition-transform ${
                  isDropdownOpen ? 'rotate-180' : ''
                }`}
              />
            </div>
          </button>

          {/* Accessible Native Select for instant dropdown fallback & test automation */}
          <select
            aria-label="Select Patient"
            value={currentPatient.id}
            onChange={(e) => {
              const selected = PATIENT_ROSTER.find((p) => p.id === e.target.value);
              if (selected) handlePatientChange(selected);
            }}
            className="sr-only"
          >
            {PATIENT_ROSTER.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.age}y, {p.gender[0]}) - {p.uhid} - {p.overallRiskPercent}%{' '}
                {p.riskCategory} Risk
              </option>
            ))}
          </select>

          {/* Dropdown Popover */}
          {isDropdownOpen && (
            <div className="absolute left-0 mt-1 w-full sm:w-[380px] bg-slate-900 border border-slate-700/80 rounded-lg shadow-2xl z-50 overflow-hidden animate-in fade-in zoom-in-95 duration-100">
              {/* Dropdown Search Filter */}
              <div className="p-2 border-b border-slate-800 bg-slate-950/70 flex items-center gap-2">
                <Search className="w-3.5 h-3.5 text-slate-400 ml-1" />
                <input
                  type="text"
                  placeholder="Filter patients by name or ID..."
                  value={filterQuery}
                  onChange={(e) => setFilterQuery(e.target.value)}
                  className="w-full text-xs bg-transparent text-slate-200 placeholder-slate-500 focus:outline-none"
                  autoFocus
                />
              </div>

              {/* Patient List */}
              <div className="max-h-72 overflow-y-auto divide-y divide-slate-800/60 p-1">
                {filteredPatients.length === 0 ? (
                  <div className="p-3 text-center text-xs text-slate-400">
                    No matching patients found.
                  </div>
                ) : (
                  filteredPatients.map((patient) => {
                    const isSelected = patient.id === currentPatient.id;
                    return (
                      <button
                        key={patient.id}
                        type="button"
                        onClick={() => handlePatientChange(patient)}
                        className={`w-full text-left p-2 rounded-md transition-all flex items-center justify-between gap-2 ${
                          isSelected
                            ? 'bg-blue-600/25 border border-blue-500/40 text-white'
                            : 'hover:bg-slate-800/80 text-slate-300'
                        }`}
                      >
                        <div className="flex items-center gap-2.5 min-w-0">
                          <img
                            src={patient.avatarUrl}
                            alt={patient.name}
                            className="w-8 h-8 rounded-full object-cover border border-slate-600 shrink-0"
                          />
                          <div className="min-w-0">
                            <div className="flex items-center gap-1.5">
                              <span className="text-xs font-bold text-slate-100 truncate">
                                {patient.name}
                              </span>
                              {isSelected && <Check className="w-3 h-3 text-blue-400 shrink-0" />}
                            </div>
                            <p className="text-[10px] text-slate-400 truncate">
                              {patient.uhid} • {patient.age}y, {patient.gender} • {patient.diagnosis}
                            </p>
                            <p className="text-[9px] text-slate-500 font-mono">
                              HbA1c: {patient.lastHba1c}% • {patient.datasetName}
                            </p>
                          </div>
                        </div>

                        <div className="text-right shrink-0">
                          <span
                            className={`text-[10px] font-bold px-1.5 py-0.5 rounded border inline-block ${getRiskBadgeColor(
                              patient.riskCategory
                            )}`}
                          >
                            {patient.overallRiskPercent}% {patient.riskCategory}
                          </span>
                        </div>
                      </button>
                    );
                  })
                )}
              </div>
            </div>
          )}
        </div>

        {/* Quick Cohort Badges (Exact photo match shortcuts) */}
        <div className="hidden xl:flex items-center gap-1 ml-1">
          {PATIENT_ROSTER.slice(0, 3).map((p) => {
            const isSelected = currentPatient.id === p.id;
            return (
              <button
                key={p.id}
                onClick={() => handlePatientChange(p)}
                className={`text-[11px] px-2.5 py-1 rounded-md font-medium transition-all ${
                  isSelected
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'bg-slate-800/80 hover:bg-slate-750 text-slate-300 border border-slate-700/80'
                }`}
              >
                <span>{p.name.split(' ')[1] || p.name}</span>
                <span className="ml-1 opacity-70">({p.overallRiskPercent}%)</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Right: View Toggle & Run Analysis Button */}
      <div className="flex flex-wrap items-center gap-2">
        {/* Toggle View: Baseline Report vs AI Risk Dashboard */}
        <div className="bg-slate-800/90 p-0.5 rounded-md border border-slate-700 flex items-center">
          <button
            type="button"
            onClick={() => onChangeView('baseline')}
            className={`px-2.5 py-1 text-xs font-semibold rounded transition-all flex items-center gap-1.5 ${
              activeView === 'baseline'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'text-slate-300 hover:text-white'
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            <span>Baseline Report</span>
          </button>
          <button
            type="button"
            onClick={() => onChangeView('analysis')}
            className={`px-2.5 py-1 text-xs font-semibold rounded transition-all flex items-center gap-1.5 ${
              activeView === 'analysis'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'text-slate-300 hover:text-white'
            }`}
          >
            <Activity className="w-3.5 h-3.5" />
            <span>AI Risk Analysis</span>
          </button>
        </div>

        {/* Primary Action Button: Run Comprehensive Risk Analysis */}
        <button
          onClick={onRunAnalysis}
          disabled={isAnalyzing}
          className={`px-3.5 py-1.5 rounded-md font-bold text-xs flex items-center justify-center gap-1.5 transition-all shadow-md ${
            isAnalyzed && activeView === 'analysis'
              ? 'bg-emerald-600 hover:bg-emerald-500 text-white ring-1 ring-emerald-400/50'
              : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white animate-pulse'
          } ${isAnalyzing ? 'opacity-70 cursor-not-allowed' : ''}`}
        >
          <Sparkles className="w-3.5 h-3.5 text-amber-300" />
          <span>
            {isAnalyzing
              ? 'Running CatBoost Inference...'
              : isAnalyzed
              ? '⚡ Re-Analyze Risk Trajectory'
              : '⚡ Run Comprehensive Risk Analysis'}
          </span>
        </button>
      </div>
    </div>
  );
};
