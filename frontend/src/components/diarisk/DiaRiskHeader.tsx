import { useState, useRef, useEffect, type FC } from 'react';
import { Search, Bell, Activity, Building2, Users } from 'lucide-react';
import { PATIENT_ROSTER } from './mockData';
import type { PatientSummaryItem } from './types';

interface DiaRiskHeaderProps {
  searchQuery: string;
  onSearchChange: (query: string) => void;
  onSelectPatient?: (patientId: string) => void;
  onOpenDirectory?: () => void;
  doctorName?: string;
  doctorTitle?: string;
  onSwitchToEnterprise?: () => void;
  onNavigateToWorkflow?: () => void;
  onNavigateToPatients?: () => void;
}

export const DiaRiskHeader: FC<DiaRiskHeaderProps> = ({
  searchQuery,
  onSearchChange,
  onSelectPatient,
  onOpenDirectory,
  doctorName = 'Dr. Priya Sharma',
  doctorTitle = 'Endocrinologist',
  onSwitchToEnterprise,
  onNavigateToWorkflow,
  onNavigateToPatients,
}) => {
  const [isSearchFocused, setIsSearchFocused] = useState(false);
  const searchContainerRef = useRef<HTMLDivElement>(null);

  // Close search suggestions on outside click
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (searchContainerRef.current && !searchContainerRef.current.contains(e.target as Node)) {
        setIsSearchFocused(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const matchingPatients = PATIENT_ROSTER.filter((p) => {
    if (!searchQuery.trim()) return true; // Show all when focused with empty query!
    const q = searchQuery.toLowerCase();
    return (
      p.name.toLowerCase().includes(q) ||
      p.uhid.toLowerCase().includes(q) ||
      p.diagnosis.toLowerCase().includes(q) ||
      p.datasetName.toLowerCase().includes(q)
    );
  });

  const handleSelectFromSearch = (patient: PatientSummaryItem) => {
    if (onSelectPatient) {
      onSelectPatient(patient.id);
    }
    onSearchChange('');
    setIsSearchFocused(false);
  };

  return (
    <header className="bg-slate-900 text-white px-4 py-2.5 flex items-center justify-between border-b border-slate-800 shadow-md sticky top-0 z-40">
      {/* Brand & Subtitle */}
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white shadow-xs">
          <Activity className="w-4 h-4" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-sm font-bold tracking-tight text-white flex items-center gap-1.5">
              <span>DiaRisk AI</span>
            </h1>
          </div>
          <p className="text-[11px] text-slate-400 font-normal">Medication-Aware Diabetes Risk Monitoring</p>
        </div>
      </div>

      {/* Center: Search Patient Input with Instant Dropdown Results */}
      <div className="flex-1 max-w-md mx-6" ref={searchContainerRef}>
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            onFocus={() => setIsSearchFocused(true)}
            placeholder="Search patient (ID, name or mobile number)..."
            className="w-full pl-9 pr-4 py-1.5 text-xs bg-slate-800/90 text-slate-100 placeholder-slate-400 rounded-md border border-slate-700 focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 transition-all"
          />

          {/* Quick Search Autocomplete Results */}
          {isSearchFocused && matchingPatients.length > 0 && (
            <div className="absolute left-0 right-0 mt-1.5 bg-slate-900 border border-slate-700 rounded-lg shadow-2xl z-50 overflow-hidden divide-y divide-slate-800 animate-in fade-in zoom-in-95 duration-100">
              <div className="px-3 py-1.5 text-[10px] font-bold text-slate-400 bg-slate-950/80 uppercase tracking-wider flex items-center justify-between">
                <span>Matching Patients ({matchingPatients.length})</span>
                <span>Select to view report</span>
              </div>
              {matchingPatients.map((p) => (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => handleSelectFromSearch(p)}
                  className="w-full text-left px-3 py-2 hover:bg-slate-800 transition-colors flex items-center justify-between gap-3"
                >
                  <div className="flex items-center gap-2.5 min-w-0">
                    <img
                      src={p.avatarUrl}
                      alt={p.name}
                      className="w-7 h-7 rounded-full object-cover border border-slate-700 shrink-0"
                    />
                    <div className="min-w-0">
                      <p className="text-xs font-bold text-slate-100 truncate">{p.name}</p>
                      <p className="text-[10px] text-slate-400 truncate">
                        {p.uhid} • {p.age}y, {p.gender} • HbA1c {p.lastHba1c}%
                      </p>
                    </div>
                  </div>
                  <span
                    className={`text-[9px] font-bold px-1.5 py-0.5 rounded border shrink-0 ${
                      p.riskCategory === 'High'
                        ? 'bg-rose-500/20 text-rose-300 border-rose-500/30'
                        : p.riskCategory === 'Moderate'
                        ? 'bg-amber-500/20 text-amber-300 border-amber-500/30'
                        : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
                    }`}
                  >
                    {p.overallRiskPercent}% {p.riskCategory}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Right: Actions, Notification, Doctor Profile, & Enterprise Switcher */}
      <div className="flex items-center gap-3">
        {onNavigateToWorkflow && (
          <button
            onClick={onNavigateToWorkflow}
            className="hidden md:flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1.5 rounded-lg bg-indigo-900/60 hover:bg-indigo-800 text-indigo-200 border border-indigo-700/50 transition-colors shadow-xs cursor-pointer"
            title="Inspect 8-Stage Research & ML Pipeline"
          >
            <Activity className="w-3.5 h-3.5 text-indigo-400" />
            <span>Research Pipeline</span>
          </button>
        )}

        {onNavigateToPatients && (
          <button
            onClick={onNavigateToPatients}
            className="hidden md:flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1.5 rounded-lg bg-teal-900/60 hover:bg-teal-800 text-teal-200 border border-teal-700/50 transition-colors shadow-xs cursor-pointer"
            title="Open 8-Section Patient Workspace"
          >
            <Users className="w-3.5 h-3.5 text-teal-400" />
            <span>Patient Workspace</span>
          </button>
        )}

        {onOpenDirectory && (
          <button
            onClick={onOpenDirectory}
            className="flex items-center gap-1.5 text-xs font-bold px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white shadow-xs transition-colors cursor-pointer"
            title="Browse all authenticated patients in datasets"
          >
            <Users className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Patient Directory</span>
            <span className="text-[10px] bg-blue-700/80 px-1.5 py-0.2 rounded-full">
              {PATIENT_ROSTER.length}
            </span>
          </button>
        )}

        {onSwitchToEnterprise && (
          <button
            onClick={onSwitchToEnterprise}
            className="hidden lg:flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-750 text-slate-300 hover:text-white border border-slate-700 transition-colors shadow-xs cursor-pointer"
            title="Switch back to Enterprise EHR Console"
          >
            <Building2 className="w-3.5 h-3.5 text-blue-400" />
            <span>Enterprise Console</span>
          </button>
        )}

        <div className="relative cursor-pointer p-1 rounded hover:bg-slate-800 text-slate-300 hover:text-white transition-colors">
          <Bell className="w-4 h-4" />
          <span className="absolute -top-0.5 -right-0.5 w-4 h-4 rounded-full bg-red-500 text-white text-[10px] font-bold flex items-center justify-center">
            3
          </span>
        </div>

        {/* Doctor Identity */}
        <div className="flex items-center gap-2 pl-2 border-l border-slate-800">
          <img
            src="https://images.unsplash.com/photo-1559839734-2b71ea197ec2?fit=crop&w=120&h=120&q=80"
            alt="Doctor"
            className="w-8 h-8 rounded-full border border-blue-400/40 object-cover"
          />
          <div className="hidden md:block text-left">
            <p className="text-xs font-semibold text-slate-100 leading-tight">{doctorName}</p>
            <p className="text-[10px] text-slate-400">{doctorTitle}</p>
          </div>
        </div>
      </div>
    </header>
  );
};
