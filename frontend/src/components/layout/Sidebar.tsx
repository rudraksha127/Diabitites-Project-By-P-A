'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  Activity,
  AlertTriangle,
  BookOpen,
  CheckSquare,
  ClipboardList,
  Clock,
  Database,
  FileText,
  Heart,
  Home,
  Pill,
  Settings,
  Shield,
  Stethoscope,
  TrendingUp,
  Users,
  X,
} from 'lucide-react';
import { useNav } from '@/components/layout/NavContext';

interface SidebarProps {
  currentPatientId?: string;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentPatientId = 'P-1001' }) => {
  const pathname = usePathname();
  const { isMobileSidebarOpen, closeMobileSidebar } = useNav();

  const isNavActive = (href: string) => {
    if (href === '/') return pathname === '/';
    return pathname.startsWith(href);
  };

  const patientSections = [
    { id: 'overview', label: 'Overview', href: `/patients/${currentPatientId}/overview`, icon: Activity },
    { id: 'timeline', label: 'Health Timeline', href: `/patients/${currentPatientId}/timeline`, icon: Clock },
    { id: 'medications', label: 'Medication & Response', href: `/patients/${currentPatientId}/medications`, icon: Pill },
    { id: 'risk', label: 'Risk Prediction', href: `/patients/${currentPatientId}/risk`, icon: TrendingUp },
    { id: 'warnings', label: 'Early Warnings', href: `/patients/${currentPatientId}/warnings`, icon: AlertTriangle, hasPulse: true },
    { id: 'data-quality', label: 'Data Quality', href: `/patients/${currentPatientId}/data-quality`, icon: Database },
    { id: 'complications', label: 'Complication Risk', href: `/patients/${currentPatientId}/complications`, icon: Heart },
    { id: 'care-plan', label: 'Care Plan', href: `/patients/${currentPatientId}/care-plan`, icon: CheckSquare },
    { id: 'clinical-data', label: 'Clinical Data', href: `/patients/${currentPatientId}/clinical-data`, icon: Stethoscope },
    { id: 'orders', label: 'E-Prescribing / Orders', href: `/patients/${currentPatientId}/orders`, icon: FileText },
    { id: 'governance', label: 'SaMD Dossier & Audit', href: `/patients/${currentPatientId}/governance`, icon: Shield },
  ];

  const renderNavContent = (isMobile: boolean = false) => (
    <div className="flex flex-col justify-between h-full">
      <div className="flex flex-col">
        {/* App Brand / Logo */}
        <div className="px-5 py-5 flex items-center justify-between border-b border-slate-800/80">
          <Link href="/" onClick={isMobile ? closeMobileSidebar : undefined} className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center text-white shadow-lg shadow-blue-500/20">
              <Activity className="w-6 h-6 stroke-[2.3]" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <h1 className="font-bold text-white tracking-tight text-base">DiaRisk AI</h1>
                <span className="text-[10px] bg-blue-500/20 text-blue-400 font-semibold px-1.5 py-0.5 rounded border border-blue-500/30">
                  v2.1
                </span>
              </div>
              <p className="text-[11px] text-cyan-400 font-medium tracking-wide">MIND-DM Clinical AI</p>
            </div>
          </Link>
          {isMobile && (
            <button
              onClick={closeMobileSidebar}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white bg-slate-800/80 hover:bg-slate-800 transition"
              aria-label="Close Mobile Menu"
            >
              <X className="w-5 h-5" />
            </button>
          )}
        </div>

        {/* Primary Navigation Links */}
        <nav className="p-3 space-y-1 text-sm font-medium">
          <Link
            href="/"
            onClick={isMobile ? closeMobileSidebar : undefined}
            className={`flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all ${
              isNavActive('/') && pathname === '/'
                ? 'bg-blue-600 text-white shadow-sm shadow-blue-600/30 font-semibold'
                : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
            }`}
          >
            <Home className="w-5 h-5" />
            <span>Home Dashboard</span>
          </Link>

          <Link
            href="/patients"
            onClick={isMobile ? closeMobileSidebar : undefined}
            className={`flex items-center justify-between px-3 py-2.5 rounded-lg transition-all ${
              isNavActive('/patients') && !pathname.includes('/patients/')
                ? 'bg-blue-600 text-white shadow-sm shadow-blue-600/30 font-semibold'
                : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
            }`}
          >
            <div className="flex items-center gap-3">
              <Users className="w-5 h-5 text-slate-400" />
              <span>Patients Directory</span>
            </div>
            <span className="text-[10px] bg-blue-500/20 text-blue-300 px-2 py-0.5 rounded-full font-mono font-semibold border border-blue-500/30">
              76,630
            </span>
          </Link>

          <Link
            href="/workflow"
            onClick={isMobile ? closeMobileSidebar : undefined}
            className={`flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all ${
              isNavActive('/workflow')
                ? 'bg-blue-600 text-white shadow-sm shadow-blue-600/30 font-semibold'
                : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
            }`}
          >
            <ClipboardList className="w-5 h-5 text-slate-400" />
            <span>Research Pipelines</span>
          </Link>
        </nav>

        {/* Patient Specific Sections */}
        <div className="px-3 pt-3">
          <div className="px-3 pb-2 text-[10px] font-bold text-slate-400 uppercase tracking-wider flex items-center justify-between">
            <span>Patient Workspace</span>
            <span className="text-cyan-400 font-mono">{currentPatientId}</span>
          </div>

          <div className="space-y-0.5">
            {patientSections.map((item) => {
              const active = pathname === item.href;
              const Icon = item.icon;
              return (
                <Link
                  key={item.id}
                  href={item.href}
                  onClick={isMobile ? closeMobileSidebar : undefined}
                  className={`flex items-center justify-between px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                    active
                      ? 'bg-slate-800 text-cyan-400 font-semibold border-l-2 border-cyan-400 pl-2.5'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
                  }`}
                >
                  <div className="flex items-center gap-2.5">
                    <Icon className={`w-4 h-4 ${active ? 'text-cyan-400' : 'text-slate-400'}`} />
                    <span>{item.label}</span>
                  </div>
                  {item.hasPulse && (
                    <span className="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
                  )}
                </Link>
              );
            })}
          </div>
        </div>
      </div>

      {/* Footer Info Widget */}
      <div className="p-4 border-t border-slate-800/80 space-y-3">
        {/* AI Engine Status */}
        <div className="bg-slate-900/90 rounded-xl p-2.5 border border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="relative">
              <span className="w-2 h-2 rounded-full bg-emerald-500 block"></span>
              <span className="w-2 h-2 rounded-full bg-emerald-500/40 absolute inset-0 animate-ping"></span>
            </div>
            <div>
              <div className="text-[11px] font-bold text-slate-200">MIND-DM Engine</div>
              <div className="text-[9px] text-emerald-400 font-medium">Online · Inference v2.1</div>
            </div>
          </div>
          <span className="text-[10px] bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded border border-slate-700">
            99.4%
          </span>
        </div>

        {/* Quick Settings & Docs */}
        <div className="flex items-center justify-between text-[11px] text-slate-400 px-1">
          <Link href="/workflow" onClick={isMobile ? closeMobileSidebar : undefined} className="hover:text-white flex items-center gap-1.5 transition">
            <Settings className="w-3.5 h-3.5" />
            <span>Pipelines</span>
          </Link>
          <a
            href="https://github.com/rudraksha127/Diabitites-Project-By-P-A"
            target="_blank"
            rel="noopener noreferrer"
            className="hover:text-white flex items-center gap-1.5 transition"
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>Research Docs</span>
          </a>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sticky Sidebar (Visible >= 1024px) */}
      <aside className="hidden lg:flex w-64 bg-[#081028] text-slate-300 flex-shrink-0 flex-col justify-between border-r border-slate-800 min-h-screen select-none z-20 sticky top-0 h-screen overflow-y-auto scrollbar-none">
        {renderNavContent(false)}
      </aside>

      {/* Mobile Drawer (Visible < 1024px when opened) */}
      {isMobileSidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          {/* Backdrop */}
          <div
            className="fixed inset-0 bg-slate-950/70 backdrop-blur-xs transition-opacity"
            onClick={closeMobileSidebar}
            aria-hidden="true"
          />

          {/* Drawer Sidebar Panel */}
          <div className="relative flex-1 flex flex-col max-w-xs w-full bg-[#081028] text-slate-300 shadow-2xl z-10 h-full overflow-y-auto animate-in slide-in-from-left duration-200">
            {renderNavContent(true)}
          </div>
        </div>
      )}
    </>
  );
};
