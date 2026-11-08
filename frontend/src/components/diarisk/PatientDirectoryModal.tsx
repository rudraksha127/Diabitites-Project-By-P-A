import { useState, useMemo, type FC } from 'react';
import {
  Search,
  X,
  User,
  Database,
  ArrowRight,
  Filter,
  CheckCircle2,
  Sparkles,
} from 'lucide-react';
import type { PatientSummaryItem, DatasetId } from './types';

interface PatientDirectoryModalProps {
  isOpen: boolean;
  onClose: () => void;
  patients: PatientSummaryItem[];
  selectedPatientId: string;
  onSelectPatient: (patientId: string) => void;
}

export const PatientDirectoryModal: FC<PatientDirectoryModalProps> = ({
  isOpen,
  onClose,
  patients,
  selectedPatientId,
  onSelectPatient,
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [cohortFilter, setCohortFilter] = useState<'ALL' | DatasetId>('ALL');
  const [riskFilter, setRiskFilter] = useState<'ALL' | 'High' | 'Moderate' | 'Low'>('ALL');

  const filteredPatients = useMemo(() => {
    return patients.filter((p) => {
      // Cohort filter
      if (cohortFilter !== 'ALL' && p.datasetId !== cohortFilter) {
        return false;
      }
      // Risk filter
      if (riskFilter !== 'ALL' && p.riskCategory !== riskFilter) {
        return false;
      }
      // Text search
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const matchesName = p.name.toLowerCase().includes(q);
        const matchesUhid = p.uhid.toLowerCase().includes(q);
        const matchesDiagnosis = p.diagnosis.toLowerCase().includes(q);
        const matchesDataset = p.datasetName.toLowerCase().includes(q);
        if (!matchesName && !matchesUhid && !matchesDiagnosis && !matchesDataset) {
          return false;
        }
      }
      return true;
    });
  }, [patients, cohortFilter, riskFilter, searchQuery]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-xs animate-fadeIn">
      <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden animate-in zoom-in-95 duration-150">
        {/* Modal Header */}
        <div className="bg-slate-900 text-white px-6 py-4 flex items-center justify-between border-b border-slate-800">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-600 text-white flex items-center justify-center shadow-xs">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-white tracking-tight">
                  Patient Cohort Directory & Clinical Inventory
                </h3>
                <span className="text-[11px] font-semibold bg-blue-500/30 text-blue-300 border border-blue-400/30 px-2 py-0.5 rounded-full">
                  {patients.length} Authenticated Patients
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-0.5">
                Select any patient to inspect their raw clinical intake data and execute individual AI model risk predictions.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white p-2 rounded-lg hover:bg-slate-800 transition-colors cursor-pointer"
            aria-label="Close directory"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Search & Filter Toolbar */}
        <div className="bg-slate-50 border-b border-slate-200 p-4 space-y-3">
          {/* Search Box */}
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by patient name, UHID, diagnosis, or medication..."
              className="w-full pl-10 pr-4 py-2 text-xs bg-white text-slate-800 placeholder-slate-400 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 shadow-2xs"
              autoFocus
            />
          </div>

          {/* Filter Pills */}
          <div className="flex flex-wrap items-center justify-between gap-3 text-xs">
            {/* Cohort Filter */}
            <div className="flex items-center gap-1.5 flex-wrap">
              <span className="text-[11px] font-semibold text-slate-500 flex items-center gap-1 mr-1">
                <Filter className="w-3 h-3" /> Dataset:
              </span>
              <button
                onClick={() => setCohortFilter('ALL')}
                className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-colors cursor-pointer ${
                  cohortFilter === 'ALL'
                    ? 'bg-blue-600 text-white font-bold shadow-2xs'
                    : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-100'
                }`}
              >
                All Datasets ({patients.length})
              </button>
              <button
                onClick={() => setCohortFilter('SYNTH_INDIA_T2D')}
                className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-colors cursor-pointer ${
                  cohortFilter === 'SYNTH_INDIA_T2D'
                    ? 'bg-blue-600 text-white font-bold shadow-2xs'
                    : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-100'
                }`}
              >
                Indian T2D (ICMR/Apollo)
              </button>
              <button
                onClick={() => setCohortFilter('SHANGHAI_CGM')}
                className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-colors cursor-pointer ${
                  cohortFilter === 'SHANGHAI_CGM'
                    ? 'bg-blue-600 text-white font-bold shadow-2xs'
                    : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-100'
                }`}
              >
                Shanghai CGM Sensor
              </button>
              <button
                onClick={() => setCohortFilter('UCI_130_INPATIENT')}
                className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-colors cursor-pointer ${
                  cohortFilter === 'UCI_130_INPATIENT'
                    ? 'bg-blue-600 text-white font-bold shadow-2xs'
                    : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-100'
                }`}
              >
                UCI-130 Inpatient
              </button>
            </div>

            {/* Risk Tier Filter */}
            <div className="flex items-center gap-1.5">
              <span className="text-[11px] font-semibold text-slate-500 mr-1">Risk:</span>
              <button
                onClick={() => setRiskFilter('ALL')}
                className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors cursor-pointer ${
                  riskFilter === 'ALL'
                    ? 'bg-slate-800 text-white font-bold'
                    : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-100'
                }`}
              >
                All
              </button>
              <button
                onClick={() => setRiskFilter('High')}
                className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors cursor-pointer ${
                  riskFilter === 'High'
                    ? 'bg-rose-600 text-white font-bold'
                    : 'bg-white text-rose-700 border border-rose-200 hover:bg-rose-50'
                }`}
              >
                High Risk
              </button>
              <button
                onClick={() => setRiskFilter('Moderate')}
                className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors cursor-pointer ${
                  riskFilter === 'Moderate'
                    ? 'bg-amber-600 text-white font-bold'
                    : 'bg-white text-amber-700 border border-amber-200 hover:bg-amber-50'
                }`}
              >
                Moderate Risk
              </button>
              <button
                onClick={() => setRiskFilter('Low')}
                className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors cursor-pointer ${
                  riskFilter === 'Low'
                    ? 'bg-emerald-600 text-white font-bold'
                    : 'bg-white text-emerald-700 border border-emerald-200 hover:bg-emerald-50'
                }`}
              >
                Low Risk
              </button>
            </div>
          </div>
        </div>

        {/* Patients Catalog List */}
        <div className="flex-1 overflow-y-auto p-4 space-y-2.5 divide-y divide-slate-100">
          {filteredPatients.length === 0 ? (
            <div className="text-center py-12 text-slate-400">
              <User className="w-8 h-8 mx-auto mb-2 opacity-40" />
              <p className="text-sm font-semibold">No matching patients found</p>
              <p className="text-xs text-slate-500 mt-1">Try adjusting your search query or filter criteria</p>
            </div>
          ) : (
            filteredPatients.map((patient) => {
              const isSelected = patient.id === selectedPatientId;
              const isHigh = patient.riskCategory === 'High';
              const isModerate = patient.riskCategory === 'Moderate';

              return (
                <div
                  key={patient.id}
                  onClick={() => {
                    onSelectPatient(patient.id);
                    onClose();
                  }}
                  className={`pt-2.5 first:pt-0 group flex items-center justify-between p-3 rounded-xl transition-all cursor-pointer border ${
                    isSelected
                      ? 'bg-blue-50/80 border-blue-300 ring-2 ring-blue-500/20 shadow-xs'
                      : 'hover:bg-slate-50 border-transparent hover:border-slate-200'
                  }`}
                >
                  {/* Left: Avatar + Identity */}
                  <div className="flex items-center gap-3.5 min-w-0">
                    <img
                      src={patient.avatarUrl}
                      alt={patient.name}
                      className="w-11 h-11 rounded-full object-cover border border-slate-200 shadow-2xs shrink-0"
                    />
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <h4 className="text-sm font-bold text-slate-900 group-hover:text-blue-700 transition-colors truncate">
                          {patient.name}
                        </h4>
                        <span className="text-[10px] font-mono text-slate-500 font-medium px-1.5 py-0.5 bg-slate-100 rounded">
                          {patient.uhid}
                        </span>
                        {isSelected && (
                          <span className="text-[10px] font-bold bg-blue-600 text-white px-2 py-0.5 rounded-full flex items-center gap-1">
                            <CheckCircle2 className="w-3 h-3" /> Selected
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-600 truncate mt-0.5">
                        <span className="font-semibold text-slate-700">{patient.diagnosis}</span>
                        <span className="mx-1.5 text-slate-300">•</span>
                        <span>{patient.age}y, {patient.gender}</span>
                      </p>
                      <div className="flex items-center gap-2 mt-1">
                        <span className="text-[10px] font-medium text-slate-500 bg-slate-100 px-2 py-0.5 rounded">
                          {patient.datasetName}
                        </span>
                        <span className="text-[10px] text-slate-400">
                          Baseline HbA1c: <strong className="text-slate-700">{patient.lastHba1c}%</strong>
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Right: Risk Badge & Select CTA */}
                  <div className="flex items-center gap-4 shrink-0">
                    <div className="text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        <span
                          className={`text-xs font-bold px-2.5 py-0.5 rounded-full border ${
                            isHigh
                              ? 'bg-rose-50 text-rose-700 border-rose-200'
                              : isModerate
                              ? 'bg-amber-50 text-amber-700 border-amber-200'
                              : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                          }`}
                        >
                          {patient.overallRiskPercent}% {patient.riskCategory} Risk
                        </span>
                      </div>
                      <p className="text-[10px] text-slate-400 mt-0.5 max-w-[140px] truncate">
                        {patient.badge}
                      </p>
                    </div>

                    <button
                      type="button"
                      className={`px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition-colors ${
                        isSelected
                          ? 'bg-blue-600 text-white'
                          : 'bg-slate-100 text-slate-700 group-hover:bg-blue-600 group-hover:text-white'
                      }`}
                    >
                      <span>{isSelected ? 'Viewing' : 'Inspect'}</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Modal Footer */}
        <div className="bg-slate-50 px-6 py-3 border-t border-slate-200 flex items-center justify-between text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-amber-500" />
            <span>Click any patient to load their baseline data, then trigger AI Model Risk Analysis.</span>
          </div>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-white border border-slate-300 hover:bg-slate-100 text-slate-700 font-semibold cursor-pointer"
          >
            Close Directory
          </button>
        </div>
      </div>
    </div>
  );
};
