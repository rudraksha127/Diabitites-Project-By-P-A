import { useState, useRef, useEffect, type FC } from 'react';
import type { DatasetId, PatientSummaryItem } from './types';
import { PATIENT_ROSTER } from './mockData';
import {
  Sparkles,
  ChevronDown,
  User,
  LayoutDashboard,
  Layers,
  FileSpreadsheet,
  Check,
  Search,
  Sliders,
} from 'lucide-react';

interface DatasetSelectorBarProps {
  selectedPatientId: string;
  onSelectPatient: (patientId: string) => void;
  selectedDataset: DatasetId;
  isAnalyzed: boolean;
  onRunAnalysis: () => void;
  isAnalyzing: boolean;
  activeView: 'overview' | 'intelligence' | 'baseline';
  onChangeView: (view: 'overview' | 'intelligence' | 'baseline') => void;
  onOpenWhatIf?: () => void;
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
  onOpenWhatIf,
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

  const getRiskChipStyle = (category: 'High' | 'Moderate' | 'Low') => {
    switch (category) {
      case 'High':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'Moderate':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'Low':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    }
  };

  const handlePatientSelect = (patient: PatientSummaryItem) => {
    onSelectPatient(patient.id);
    setIsDropdownOpen(false);
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200/90 shadow-[0_1px_3px_rgba(0,0,0,0.03)] p-2.5 sm:px-4 sm:py-3 flex flex-col lg:flex-row lg:items-center justify-between gap-3">
      {/* Left: Patient Selector Dropdown */}
      <div className="flex flex-col sm:flex-row sm:items-center gap-3">
        <div className="flex items-center gap-1.5 text-slate-500">
          <User className="w-4 h-4 text-slate-400" />
          <span className="text-xs font-semibold text-slate-600 uppercase tracking-wider">
            Select Dataset / Patient:
          </span>
        </div>

        {/* Custom Clean Dropdown */}
        <div className="relative" ref={dropdownRef}>
          <button
            type="button"
            onClick={() => setIsDropdownOpen(!isDropdownOpen)}
            className="w-full sm:w-auto flex items-center justify-between gap-3 px-3 py-1.5 bg-slate-50/90 hover:bg-slate-100/80 border border-slate-200 hover:border-slate-300 rounded-lg transition-all text-left min-w-[280px]"
            aria-expanded={isDropdownOpen}
          >
            <div className="flex items-center gap-2.5 min-w-0">
              <img
                src={currentPatient.avatarUrl}
                alt={currentPatient.name}
                className="w-6 h-6 rounded-full object-cover border border-slate-200 shrink-0"
              />
              <div className="min-w-0">
                <span className="text-xs font-bold text-slate-900 block truncate">
                  {currentPatient.name}
                </span>
                <span className="text-[10px] text-slate-500 block truncate font-mono">
                  {currentPatient.uhid} • {currentPatient.age}y, {currentPatient.gender[0]} • HbA1c{' '}
                  {currentPatient.lastHba1c}%
                </span>
              </div>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              <span
                className={`text-[10px] font-bold px-1.5 py-0.5 rounded-md border ${getRiskChipStyle(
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

          {/* Accessible Native Select for Automated Testing and Mobile */}
          <select
            aria-label="Select Patient"
            value={currentPatient.id}
            onChange={(e) => {
              const selected = PATIENT_ROSTER.find((p) => p.id === e.target.value);
              if (selected) handlePatientSelect(selected);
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

          {/* Dropdown Menu Popover */}
          {isDropdownOpen && (
            <div className="absolute left-0 mt-1.5 w-full sm:w-[380px] bg-white border border-slate-200 rounded-xl shadow-xl z-50 overflow-hidden divide-y divide-slate-100">
              {/* Filter Input */}
              <div className="p-2.5 bg-slate-50/70 flex items-center gap-2">
                <Search className="w-3.5 h-3.5 text-slate-400 ml-1" />
                <input
                  type="text"
                  placeholder="Search patient by name or ID..."
                  value={filterQuery}
                  onChange={(e) => setFilterQuery(e.target.value)}
                  className="w-full text-xs bg-transparent text-slate-800 placeholder-slate-400 focus:outline-none"
                  autoFocus
                />
              </div>

              {/* Roster Items */}
              <div className="max-h-72 overflow-y-auto divide-y divide-slate-100 p-1">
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
                        onClick={() => handlePatientSelect(patient)}
                        className={`w-full text-left p-2.5 rounded-lg transition-colors flex items-center justify-between gap-3 ${
                          isSelected
                            ? 'bg-blue-50/70 border border-blue-200 text-blue-900'
                            : 'hover:bg-slate-50 text-slate-700'
                        }`}
                      >
                        <div className="flex items-center gap-2.5 min-w-0">
                          <img
                            src={patient.avatarUrl}
                            alt={patient.name}
                            className="w-8 h-8 rounded-full object-cover border border-slate-200 shrink-0"
                          />
                          <div className="min-w-0">
                            <div className="flex items-center gap-1.5">
                              <span className="text-xs font-bold text-slate-900 truncate">
                                {patient.name}
                              </span>
                              {isSelected && <Check className="w-3.5 h-3.5 text-blue-600 shrink-0" />}
                            </div>
                            <p className="text-[10px] text-slate-500 truncate">
                              {patient.uhid} • {patient.age}y, {patient.gender} • {patient.diagnosis}
                            </p>
                            <p className="text-[9px] text-slate-400 font-mono">
                              HbA1c: {patient.lastHba1c}% • {patient.datasetName}
                            </p>
                          </div>
                        </div>

                        <div className="text-right shrink-0">
                          <span
                            className={`text-[10px] font-bold px-1.5 py-0.5 rounded border inline-block ${getRiskChipStyle(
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
      </div>

      {/* Center & Right: Clean Segmented View Navigation & Run Button */}
      <div className="flex flex-wrap items-center gap-2.5">
        {/* Segmented View Switcher */}
        <div className="bg-slate-100 p-0.5 rounded-lg border border-slate-200/60 flex items-center">
          <button
            type="button"
            onClick={() => onChangeView('overview')}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 ${
              activeView === 'overview'
                ? 'bg-white text-slate-900 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <LayoutDashboard className="w-3.5 h-3.5 text-blue-600" />
            <span>Overview Dashboard</span>
          </button>

          <button
            type="button"
            onClick={() => onChangeView('intelligence')}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 ${
              activeView === 'intelligence'
                ? 'bg-white text-slate-900 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <Layers className="w-3.5 h-3.5 text-indigo-600" />
            <span>Clinical Intelligence</span>
          </button>

          <button
            type="button"
            onClick={() => onChangeView('baseline')}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all flex items-center gap-1.5 ${
              activeView === 'baseline'
                ? 'bg-white text-slate-900 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-600" />
            <span>Baseline Records</span>
          </button>
        </div>

        {/* Quick Simulator Launcher */}
        {onOpenWhatIf && (
          <button
            type="button"
            onClick={onOpenWhatIf}
            className="hidden sm:flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1.5 rounded-lg bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 transition-colors shadow-xs"
            title="Launch Interactive What-If Digital Twin"
          >
            <Sliders className="w-3.5 h-3.5 text-indigo-600" />
            <span>What-If Twin</span>
          </button>
        )}

        {/* Action Button: Run Comprehensive Risk Analysis */}
        <button
          onClick={onRunAnalysis}
          disabled={isAnalyzing}
          className={`px-3.5 py-1.5 rounded-lg font-bold text-xs flex items-center justify-center gap-1.5 transition-all shadow-xs ${
            isAnalyzed && activeView === 'overview'
              ? 'bg-slate-900 hover:bg-slate-800 text-white'
              : 'bg-blue-600 hover:bg-blue-700 text-white'
          } ${isAnalyzing ? 'opacity-70 cursor-not-allowed' : ''}`}
        >
          <Sparkles className="w-3.5 h-3.5 text-amber-300" />
          <span>
            {isAnalyzing
              ? 'Inferring CatBoost Pipeline...'
              : isAnalyzed
              ? '⚡ Re-Analyze Risk Trajectory'
              : '⚡ Run Comprehensive Risk Analysis'}
          </span>
        </button>
      </div>
    </div>
  );
};
