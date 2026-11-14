'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  Calendar,
  CheckSquare,
  ClipboardList,
  Clock,
  Database,
  FileCheck,
  FileText,
  Heart,
  Home,
  LineChart,
  Pill,
  Settings,
  Shield,
  Sparkles,
  Stethoscope,
  TrendingUp,
  Users,
} from 'lucide-react';

interface SidebarProps {
  currentPatientId?: string;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentPatientId = 'P-1001' }) => {
  const pathname = usePathname();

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

  return (
    <aside className="w-64 bg-[#081028] text-slate-300 flex-shrink-0 flex flex-col justify-between border-r border-slate-800 min-h-screen select-none z-20 sticky top-0 h-screen overflow-y-auto scrollbar-none">
      <div className="flex flex-col">
        {/* App Brand / Logo */}
        <div className="px-5 py-5 flex items-center gap-3 border-b border-slate-800/80">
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
        </div>

        {/* Primary Navigation Links */}
        <nav className="p-3 space-y-1 text-sm font-medium">
          <Link
            href="/"
            className={`flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all ${isNavActive('/') && pathname === '/'
                ? 'bg-blue-600 text-white shadow-sm shadow-blue-600/30 font-semibold'
                : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
              }`}
          >
            <Home className="w-5 h-5" />
            <span>Home</span>
          </Link>

          <Link
            href="/workflow"
            className={`flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all ${isNavActive('/workflow')
                ? 'bg-blue-600 text-white shadow-sm shadow-blue-600/30 font-semibold'
                : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
              }`}
          >
            <ClipboardList className="w-5 h-5 text-slate-400" />
            <span>Workflow</span>
          </Link>

          <Link
            href="/patients"
            className={`flex items-center justify-between px-3 py-2.5 rounded-lg transition-all ${isNavActive('/patients') && !pathname.includes('/patients/')
                ? 'bg-blue-600 text-white shadow-sm shadow-blue-600/30 font-semibold'
                : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
              }`}
          >
            <div className="flex items-center gap-3">
              <Users className="w-5 h-5 text-slate-400" />
              <span>Patients</span>
            </div>
            <span className="text-xs bg-slate-800 text-blue-300 px-2 py-0.5 rounded-full font-semibold border border-slate-700">
              76,630
            </span>
          </Link>

          {/* Patient Workspace Sub-Tree */}
          <div className="pt-4 pb-1 px-3 flex items-center justify-between">
            <p className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Patient Workspace</p>
            <span className="text-[10px] text-blue-400 font-mono bg-blue-900/40 px-1 rounded">{currentPatientId}</span>
          </div>

          <div className="space-y-0.5 text-xs text-slate-400 pl-2">
            {patientSections.map((sec) => {
              const Icon = sec.icon;
              const active = pathname === sec.href;
              return (
                <Link
                  key={sec.id}
                  href={sec.href}
                  className={`flex items-center justify-between px-3 py-2 rounded-lg transition ${active
                      ? 'bg-blue-600 text-white font-bold shadow-xs'
                      : 'hover:text-white hover:bg-slate-800/50'
                    }`}
                >
                  <div className="flex items-center gap-2.5">
                    <Icon className={`w-4 h-4 ${active ? 'text-white' : 'text-slate-400'}`} />
                    <span>{sec.label}</span>
                  </div>
                  {sec.hasPulse && !active && (
                    <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
                  )}
                </Link>
              );
            })}
          </div>
        </nav>
      </div>

      {/* Sidebar Bottom Status */}
      <div className="p-3.5 border-t border-slate-800/80 space-y-3">
        {/* AI Engine Online Widget */}
        <div className="bg-slate-900/90 rounded-xl p-3 border border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="relative">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 block"></span>
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500/40 absolute inset-0 animate-ping"></span>
            </div>
            <div>
              <div className="text-[11px] font-bold text-slate-200">MIND-DM Engine</div>
              <div className="text-[10px] text-emerald-400 font-medium">Online · Inference v2.1</div>
            </div>
          </div>
          <span className="text-[10px] bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded border border-slate-700">
            99.4%
          </span>
        </div>

        {/* Quick Settings & Docs */}
        <div className="flex items-center justify-between text-xs text-slate-400 px-1">
          <Link href="/workflow" className="hover:text-white flex items-center gap-1.5 transition">
            <Settings className="w-3.5 h-3.5" />
            <span>Pipelines</span>
          </Link>
          <a
            href="https://github.com"
            target="_blank"
            rel="noopener noreferrer"
            className="hover:text-white flex items-center gap-1.5 transition"
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>Research Docs</span>
          </a>
        </div>
      </div>
    </aside>
  );
};

