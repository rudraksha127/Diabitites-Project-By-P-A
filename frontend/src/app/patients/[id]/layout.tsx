'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  Activity,
  AlertTriangle,
  Calendar,
  CheckSquare,
  Clock,
  Database,
  FileText,
  Heart,
  LineChart,
  Pill,
  Shield,
  Stethoscope,
  TrendingUp,
  User,
} from 'lucide-react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { StatutoryFooter } from '@/components/layout/StatutoryFooter';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail, SHOWCASE_PATIENTS } from '@/lib/realDatasetService';

export default function PatientWorkspaceLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: { id: string };
}) {
  const patientId = params.id;
  const pathname = usePathname();
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);

  useEffect(() => {
    fetchPatientDetail(patientId).then(setPatient);
  }, [patientId]);

  const tabs = [
    { id: 'overview', step: '01', label: 'Overview', href: `/patients/${patientId}/overview`, icon: Activity },
    { id: 'timeline', step: '02', label: 'Health Timeline', href: `/patients/${patientId}/timeline`, icon: Clock },
    { id: 'medications', step: '03', label: 'Medication & Response', href: `/patients/${patientId}/medications`, icon: Pill },
    { id: 'risk', step: '04', label: 'Risk Prediction', href: `/patients/${patientId}/risk`, icon: TrendingUp },
    { id: 'warnings', step: '05', label: 'Early Warnings', href: `/patients/${patientId}/warnings`, icon: AlertTriangle, badge: '3' },
    { id: 'data-quality', step: '06', label: 'Data Quality', href: `/patients/${patientId}/data-quality`, icon: Database, badge: '85%' },
    { id: 'complications', step: '07', label: 'Complication Risk', href: `/patients/${patientId}/complications`, icon: Heart },
    { id: 'care-plan', step: '08', label: 'Care Plan', href: `/patients/${patientId}/care-plan`, icon: CheckSquare },
    { id: 'clinical-data', step: '09', label: 'Clinical Data', href: `/patients/${patientId}/clinical-data`, icon: Stethoscope },
    { id: 'orders', step: '10', label: 'Orders / Rx', href: `/patients/${patientId}/orders`, icon: FileText },
    { id: 'governance', step: '11', label: 'SaMD Dossier', href: `/patients/${patientId}/governance`, icon: Shield },
  ];

  return (
    <div className="flex min-h-screen w-full bg-[#F8FAFC]">
      <Sidebar currentPatientId={patientId} />
      <div className="flex-1 flex flex-col min-w-0 bg-[#F8FAFC]">
        <Header patient={patient || undefined} />

        <div className="p-3 sm:p-5 md:p-6 lg:p-8 space-y-5 max-w-[1700px] w-full mx-auto">
          {/* Patient Profile Ribbon */}
          {patient && (
            <div className="bg-white rounded-2xl border border-slate-200/90 p-4 shadow-xs flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
              <div className="flex items-center gap-3.5">
                <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-blue-600 to-sky-400 text-white font-bold flex items-center justify-center text-base shadow-sm">
                  {patient.name.split(' ').map((n) => n[0]).join('')}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-base font-extrabold text-slate-900">{patient.name}</h2>
                    <span className="text-xs font-mono font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded-md border border-blue-200">
                      {patient.id}
                    </span>
                    <span className="text-[11px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200 flex items-center gap-1">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span> Active Patient
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-1">
                    {patient.gender === 'M' ? 'Male' : 'Female'} · {patient.age} years · {patient.diabetesType} · Duration: {patient.durationYears}y · BMI: {patient.bmi} kg/m² ({patient.bmiCategory}) · UHID: {patient.uhid}
                  </p>
                </div>
              </div>

              {/* Quick Switch Showcase Ribbon */}
              <div className="flex items-center gap-1.5 overflow-x-auto max-w-md scrollbar-none text-xs">
                <span className="text-[11px] text-slate-400 font-semibold mr-1">Switch:</span>
                {SHOWCASE_PATIENTS.slice(0, 5).map((p) => {
                  const isCurrent = p.id === patientId;
                  return (
                    <Link
                      key={p.id}
                      href={`/patients/${p.id}/overview`}
                      className={`px-2.5 py-1 rounded-xl font-bold whitespace-nowrap transition flex items-center gap-1 ${isCurrent
                          ? 'bg-blue-600 text-white shadow-xs'
                          : 'bg-slate-50 border border-slate-200 hover:bg-slate-100 text-slate-700'
                        }`}
                    >
                      <span>{p.name.split(' ')[0]}</span>
                      <span className="text-[9px] opacity-80">{p.riskPercent}%</span>
                    </Link>
                  );
                })}
              </div>
            </div>
          )}

          {/* Subnavigation Tabs Ribbon */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-1.5 shadow-xs overflow-x-auto scrollbar-none flex items-center gap-1">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const active = pathname === tab.href;
              return (
                <Link
                  key={tab.id}
                  href={tab.href}
                  className={`px-3 py-2 text-xs font-bold rounded-xl transition-all flex items-center gap-2 whitespace-nowrap ${active
                      ? 'bg-blue-600 text-white shadow-xs'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                    }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${active ? 'text-white' : 'text-slate-400'}`} />
                  <span>
                    <span className="opacity-70 mr-1">{tab.step}</span>
                    {tab.label}
                  </span>
                  {tab.badge && (
                    <span
                      className={`text-[9px] px-1.5 py-0.2 rounded-full font-mono ${active ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-600'
                        }`}
                    >
                      {tab.badge}
                    </span>
                  )}
                </Link>
              );
            })}
          </div>

          {/* Section Dynamic Children Content */}
          <main className="space-y-6">{children}</main>
        </div>

        <StatutoryFooter />
      </div>
    </div>
  );
}

