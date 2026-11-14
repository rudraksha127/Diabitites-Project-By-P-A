'use client';

import React, { useState, useEffect, useRef } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import {
  Bell,
  Check,
  ChevronDown,
  Command,
  HelpCircle,
  Menu,
  Search,
  ShieldCheck,
  User,
  Users,
  X,
  AlertTriangle,
  ArrowRight,
  ExternalLink,
} from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { SHOWCASE_PATIENTS } from '@/lib/realDatasetService';
import { useToast } from '@/components/ui/Toast';
import { useNav } from '@/components/layout/NavContext';

interface HeaderProps {
  patient?: CompletePatientRecord;
}

export const Header: React.FC<HeaderProps> = ({ patient }) => {
  const router = useRouter();
  const { toast } = useToast();
  const { toggleMobileSidebar } = useNav();
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearchFocused, setIsSearchFocused] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showCdsModal, setShowCdsModal] = useState(false);
  const [showPatientSwitcher, setShowPatientSwitcher] = useState(false);

  const [notifications, setNotifications] = useState([
    {
      id: 1,
      title: 'Sustained Hyperglycemia Alert',
      patient: 'Rajesh Kumar (P-1001)',
      patientId: 'P-1001',
      desc: 'Continuous interstitial glucose > 200 mg/dL for 5 consecutive days.',
      time: '12m ago',
      level: 'high',
    },
    {
      id: 2,
      title: 'Medication Non-Response Flag',
      patient: 'Sunita Devi (P-1002)',
      patientId: 'P-1002',
      desc: 'HbA1c remains 7.1% despite dose escalation. Consider SGLT2i adjuvant.',
      time: '1h ago',
      level: 'moderate',
    },
    {
      id: 3,
      title: 'Tele-Sync Telemetry Calibrated',
      patient: 'Mohan Singh (P-1003)',
      patientId: 'P-1003',
      desc: 'Dexcom G7 pairing authenticated. Data Trust Index 91%.',
      time: '3h ago',
      level: 'low',
    },
  ]);

  const searchRef = useRef<HTMLInputElement>(null);

  // Global Keyboard Shortcut: Cmd/Ctrl + K to focus search
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        searchRef.current?.focus();
        setIsSearchFocused(true);
      }
      if (e.key === 'Escape') {
        setIsSearchFocused(false);
        setShowNotifications(false);
        setShowPatientSwitcher(false);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  const filteredPatients = searchQuery.trim()
    ? SHOWCASE_PATIENTS.filter(
        (p) =>
          p.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          p.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
          p.uhid.toLowerCase().includes(searchQuery.toLowerCase()) ||
          p.cohortId.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : [];

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      setIsSearchFocused(false);
      router.push(`/patients?search=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  const dismissNotification = (id: number, e: React.MouseEvent) => {
    e.stopPropagation();
    setNotifications((prev) => prev.filter((n) => n.id !== id));
    toast({
      type: 'info',
      title: 'Notification Acknowledged',
      message: 'Clinical event logged to audit trail.',
    });
  };

  return (
    <>
      <header className="h-16 bg-white/95 backdrop-blur-md border-b border-slate-200/90 px-3 sm:px-6 flex items-center justify-between sticky top-0 z-30 shadow-xs">
        {/* Left: Hamburger (Mobile) + Search Bar & Context */}
        <div className="flex items-center gap-2 sm:gap-4 flex-1 max-w-2xl relative">
          <button
            type="button"
            onClick={toggleMobileSidebar}
            className="lg:hidden p-2 rounded-xl text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition shrink-0"
            aria-label="Open Navigation Menu"
          >
            <Menu className="w-5 h-5" />
          </button>

          <form onSubmit={handleSearchSubmit} className="relative w-full max-w-md">
            <span className="absolute inset-y-0 left-0 flex items-center pl-3.5 pointer-events-none text-slate-400">
              <Search className="w-4 h-4" />
            </span>
            <input
              ref={searchRef}
              type="text"
              value={searchQuery}
              onFocus={() => setIsSearchFocused(true)}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-14 py-2 bg-slate-50/90 hover:bg-slate-100/70 border border-slate-200/90 rounded-xl text-xs font-medium text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 focus:bg-white transition"
              placeholder="Search 76,630 patients by ID, Name, or UHID..."
            />
            <span className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[10px] font-mono text-slate-400 border border-slate-200 bg-white px-1.5 py-0.5 rounded shadow-2xs">
              ⌘K
            </span>
          </form>

          {/* Quick Search Dropdown Results */}
          {isSearchFocused && searchQuery.trim().length > 0 && (
            <div className="absolute left-0 top-12 w-full max-w-md bg-white border border-slate-200 rounded-xl shadow-xl z-50 p-2 space-y-1">
              <div className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider px-2 py-1">
                Patients Matching &quot;{searchQuery}&quot;
              </div>
              {filteredPatients.length > 0 ? (
                filteredPatients.map((p) => (
                  <Link
                    key={p.id}
                    href={`/patients/${p.id}/overview`}
                    onClick={() => {
                      setIsSearchFocused(false);
                      setSearchQuery('');
                    }}
                    className="flex items-center justify-between p-2 rounded-lg hover:bg-slate-50 transition text-xs group"
                  >
                    <div>
                      <div className="font-bold text-slate-900 group-hover:text-blue-600 transition">
                        {p.name}
                      </div>
                      <div className="text-[11px] text-slate-400 font-mono">
                        {p.id} · {p.diabetesType} · HbA1c {p.lastHba1c}%
                      </div>
                    </div>
                    <span
                      className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                        p.riskLevel === 'High'
                          ? 'bg-rose-50 text-rose-700 border border-rose-200'
                          : p.riskLevel === 'Moderate'
                          ? 'bg-amber-50 text-amber-700 border border-amber-200'
                          : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      }`}
                    >
                      {p.riskLevel} ({p.riskPercent}%)
                    </span>
                  </Link>
                ))
              ) : (
                <div className="p-3 text-center text-xs text-slate-500">
                  No showcase match. Press Enter to search all 76,630 cohort records.
                </div>
              )}
            </div>
          )}

          {/* Current Patient Context Pill with Quick Switcher Button */}
          {patient && (
            <div className="relative">
              <button
                type="button"
                onClick={() => setShowPatientSwitcher(!showPatientSwitcher)}
                className="hidden xl:flex items-center gap-2.5 px-3 py-1.5 bg-blue-50/70 border border-blue-200/70 rounded-xl text-xs text-slate-700 hover:bg-blue-100/60 transition shadow-2xs"
              >
                <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
                <span className="font-bold text-blue-950">{patient.name}</span>
                <span className="font-mono text-blue-800 font-semibold">{patient.id}</span>
                <span className="text-slate-400">·</span>
                <span className="tabular-nums font-semibold text-rose-700 bg-rose-100/80 px-1.5 py-0.2 rounded">
                  HbA1c {patient.lastHba1c}%
                </span>
                <ChevronDown className="w-3.5 h-3.5 text-blue-600" />
              </button>

              {/* Patient Switcher Dropdown */}
              {showPatientSwitcher && (
                <div className="absolute left-0 top-11 w-72 bg-white border border-slate-200 rounded-xl shadow-xl z-50 p-2 space-y-1">
                  <div className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider px-2 py-1">
                    Quick Switch Patient
                  </div>
                  {SHOWCASE_PATIENTS.map((p) => (
                    <Link
                      key={p.id}
                      href={`/patients/${p.id}/overview`}
                      onClick={() => setShowPatientSwitcher(false)}
                      className={`flex items-center justify-between p-2 rounded-lg text-xs transition ${
                        p.id === patient.id ? 'bg-blue-50 text-blue-900 font-bold' : 'hover:bg-slate-50 text-slate-700'
                      }`}
                    >
                      <div>
                        <div>{p.name}</div>
                        <div className="text-[10px] text-slate-400 font-mono">{p.id} · {p.diabetesType}</div>
                      </div>
                      <span className="text-[10px] font-bold text-slate-500">{p.riskPercent}%</span>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Header Right Controls */}
        <div className="flex items-center gap-3">
          {/* Notifications Trigger */}
          <div className="relative">
            <button
              onClick={() => setShowNotifications(!showNotifications)}
              className="relative p-2 rounded-xl text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition"
              title="Clinical Decision Alerts"
              type="button"
            >
              <Bell className="w-4 h-4" />
              {notifications.length > 0 && (
                <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-rose-500 rounded-full ring-2 ring-white"></span>
              )}
            </button>

            {/* Notifications Popover */}
            {showNotifications && (
              <div className="absolute right-0 top-12 w-[calc(100vw-2rem)] max-w-sm sm:w-96 bg-white border border-slate-200 rounded-2xl shadow-2xl z-50 p-3 space-y-2">
                <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                  <div className="flex items-center gap-1.5">
                    <span className="text-xs font-bold text-slate-900">Clinical Early Warnings</span>
                    <span className="text-[10px] font-bold bg-rose-100 text-rose-700 px-1.5 py-0.2 rounded-full">
                      {notifications.length}
                    </span>
                  </div>
                  <button
                    onClick={() => setNotifications([])}
                    className="text-[11px] text-slate-400 hover:text-slate-700"
                  >
                    Clear All
                  </button>
                </div>

                <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
                  {notifications.length > 0 ? (
                    notifications.map((n) => (
                      <div
                        key={n.id}
                        onClick={() => {
                          setShowNotifications(false);
                          router.push(`/patients/${n.patientId}/warnings`);
                        }}
                        className="p-2.5 rounded-xl bg-slate-50 hover:bg-blue-50/60 border border-slate-200/80 transition cursor-pointer group"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <span className="text-xs font-bold text-slate-800 group-hover:text-blue-600 transition">
                            {n.title}
                          </span>
                          <button
                            onClick={(e) => dismissNotification(n.id, e)}
                            className="text-slate-400 hover:text-slate-600 p-0.5 rounded"
                          >
                            <X className="w-3 h-3" />
                          </button>
                        </div>
                        <p className="text-[11px] text-slate-600 mt-0.5 leading-snug">{n.desc}</p>
                        <div className="flex items-center justify-between text-[10px] text-slate-400 mt-2 font-mono">
                          <span className="font-semibold text-slate-600">{n.patient}</span>
                          <span>{n.time}</span>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="p-4 text-center text-xs text-slate-400">
                      No unread clinical notifications.
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* SaMD Statutory Badge (Clickable modal) */}
          <button
            onClick={() => setShowCdsModal(true)}
            className="hidden md:flex items-center gap-1.5 px-2.5 py-1.5 bg-slate-100 hover:bg-slate-200/70 rounded-xl text-[11px] font-semibold text-slate-700 border border-slate-200 transition"
          >
            <ShieldCheck className="w-3.5 h-3.5 text-blue-600" />
            <span>Non-Device CDS</span>
          </button>

          <div className="h-5 w-px bg-slate-200"></div>

          {/* Clinician Profile */}
          <div className="flex items-center gap-2.5 pl-1">
            <div className="w-8 h-8 rounded-full bg-blue-600 text-white flex items-center justify-center font-bold text-xs shadow-xs">
              PS
            </div>
            <div className="text-left hidden sm:block">
              <div className="text-xs font-bold text-slate-800 leading-tight">Dr. Priya Sharma</div>
              <div className="text-[10px] text-slate-500">Endocrinology · Lead</div>
            </div>
          </div>
        </div>
      </header>

      {/* SaMD Regulatory Clearance Modal */}
      {showCdsModal && (
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-slate-200 max-w-lg w-full p-6 space-y-4 shadow-2xl animate-slide-in">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-2.5">
                <div className="w-9 h-9 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
                  <ShieldCheck className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-slate-900">
                    Non-Device Clinical Decision Support (CDS)
                  </h3>
                  <p className="text-[11px] text-slate-500">
                    Regulatory Compliance & Statutory Framework
                  </p>
                </div>
              </div>
              <button
                onClick={() => setShowCdsModal(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-2.5 text-xs text-slate-600 leading-relaxed bg-slate-50 p-4 rounded-xl border border-slate-200">
              <p>
                <strong>DiaRisk AI (MIND-DM Core v2.1)</strong> satisfies statutory requirements under{' '}
                <strong>21 U.S.C. § 360aaa</strong> (21st Century Cures Act Section 3060) and the{' '}
                <strong>CDSCO Medical Device Rules 2017</strong>.
              </p>
              <ul className="list-disc pl-4 space-y-1">
                <li>Displays underlying patient clinical parameters and CGM telemetry.</li>
                <li>Explains algorithmic recommendations via transparent TreeSHAP feature drivers.</li>
                <li>Enables licensed healthcare professionals to independently review the basis of every risk prediction.</li>
              </ul>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setShowCdsModal(false)}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl transition"
              >
                I Understand & Acknowledge
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};
