'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Database,
  Eye,
  Filter,
  Plus,
  Search,
  Users,
} from 'lucide-react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { StatutoryFooter } from '@/components/layout/StatutoryFooter';
import { CohortId, PatientListItem, RiskLevel } from '@/types/clinical';
import { fetchPatientList, GLOBAL_METRICS } from '@/lib/realDatasetService';

export default function PatientsDirectoryPage() {
  const [selectedCohort, setSelectedCohort] = useState<CohortId>('ALL');
  const [selectedRisk, setSelectedRisk] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [patients, setPatients] = useState<PatientListItem[]>([]);
  const [totalCount, setTotalCount] = useState<number>(GLOBAL_METRICS.totalPatients);
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  useEffect(() => {
    setIsLoading(true);
    fetchPatientList(selectedCohort, selectedRisk, searchQuery).then((res) => {
      setPatients(res.patients);
      setTotalCount(res.total || GLOBAL_METRICS.totalPatients);
      setIsLoading(false);
    });
  }, [selectedCohort, selectedRisk, searchQuery]);

  return (
    <div className="flex min-h-screen w-full bg-[#F8FAFC]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 bg-[#F8FAFC]">
        <Header />

        <main className="flex-1 p-6 space-y-6 max-w-[1600px] w-full mx-auto">
          {/* Header Title Bar */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
                <Users className="w-5 h-5 stroke-[2.2]" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-slate-900 tracking-tight leading-none">
                  Patients Directory
                </h1>
                <p className="text-xs text-slate-500 font-normal mt-0.5">
                  Manage and select patients for detailed analysis, risk monitoring and clinical decision support.
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-500 font-semibold bg-white border border-slate-200 px-3 py-1.5 rounded-lg shadow-2xs">
                Active Cohort Size: <strong className="text-slate-900">76,630</strong>
              </span>
            </div>
          </div>

          {/* 4 Summary Metric Cards */}
          <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-xl p-4 border border-slate-200/80 shadow-sm flex items-center justify-between hover:shadow transition-shadow">
              <div>
                <div className="text-2xl font-bold text-slate-900">{GLOBAL_METRICS.totalPatients.toLocaleString()}</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">Total Ingested Patients</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
                <Users className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white rounded-xl p-4 border border-slate-200/80 shadow-sm flex items-center justify-between hover:shadow transition-shadow">
              <div>
                <div className="text-2xl font-bold text-rose-600">{GLOBAL_METRICS.highRiskCount.toLocaleString()}</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">High Risk (25.0%)</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center">
                <AlertTriangle className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white rounded-xl p-4 border border-slate-200/80 shadow-sm flex items-center justify-between hover:shadow transition-shadow">
              <div>
                <div className="text-2xl font-bold text-amber-600">{GLOBAL_METRICS.moderateRiskCount.toLocaleString()}</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">Moderate Risk (33.7%)</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center">
                <Activity className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white rounded-xl p-4 border border-slate-200/80 shadow-sm flex items-center justify-between hover:shadow transition-shadow">
              <div>
                <div className="text-2xl font-bold text-emerald-600">{GLOBAL_METRICS.lowRiskCount.toLocaleString()}</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">Low Risk (41.3%)</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
                <CheckCircle2 className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>
          </section>

          {/* Cohort Tabs Ribbon */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-2 shadow-xs flex items-center gap-1.5 overflow-x-auto scrollbar-none">
            {[
              { id: 'ALL', label: 'All Ingested Cohorts', count: '76,630' },
              { id: 'SYNTH_INDIA_T2D', label: 'Synthetic India T2D', count: '4,993' },
              { id: 'SHANGHAI_T2DM', label: 'Shanghai T2DM (CGM)', count: '107' },
              { id: 'SHANGHAI_T1DM', label: 'Shanghai T1DM (CGM)', count: '12' },
              { id: 'UCI_130_HOSPITALS', label: 'UCI 130-US Hospitals', count: '71,518' },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setSelectedCohort(tab.id as CohortId)}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
                  selectedCohort === tab.id
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <span>{tab.label}</span>
                <span
                  className={`text-[10px] px-1.5 py-0.2 rounded-full font-mono ${
                    selectedCohort === tab.id ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-600'
                  }`}
                >
                  {tab.count}
                </span>
              </button>
            ))}
          </div>

          {/* Search & Filter Toolbar */}
          <div className="flex flex-col sm:flex-row items-center justify-between gap-3 bg-white p-3.5 rounded-2xl border border-slate-200/90 shadow-xs">
            <div className="relative w-full sm:w-96">
              <span className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none text-slate-400">
                <Search className="w-4 h-4" />
              </span>
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search by Patient ID, Name, or Alert..."
                className="w-full pl-9 pr-4 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div className="flex items-center gap-2 w-full sm:w-auto">
              <select
                value={selectedRisk}
                onChange={(e) => setSelectedRisk(e.target.value)}
                aria-label="Filter by Risk Level"
                className="text-xs font-semibold bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="ALL">All Risk Levels</option>
                <option value="high">High Risk</option>
                <option value="moderate">Moderate Risk</option>
                <option value="low">Low Risk</option>
              </select>

              <button
                type="button"
                className="px-3.5 py-2 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl shadow-xs transition flex items-center gap-1.5 whitespace-nowrap"
              >
                <Plus className="w-4 h-4" />
                <span>Add Patient</span>
              </button>
            </div>
          </div>

          {/* Patients Table */}
          <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead>
                  <tr className="bg-slate-50/70 border-b border-slate-200 text-slate-500 font-bold uppercase tracking-wider text-[11px]">
                    <th className="py-3.5 px-4 w-12 text-center">#</th>
                    <th className="py-3.5 px-4">Patient ID</th>
                    <th className="py-3.5 px-4">Name</th>
                    <th className="py-3.5 px-4">Age / Sex</th>
                    <th className="py-3.5 px-4">Diabetes Type</th>
                    <th className="py-3.5 px-4">Duration</th>
                    <th className="py-3.5 px-4">Last HbA1c</th>
                    <th className="py-3.5 px-4">Risk Level</th>
                    <th className="py-3.5 px-4">Key Alerts</th>
                    <th className="py-3.5 px-4">Last Updated</th>
                    <th className="py-3.5 px-4 text-center">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-medium">
                  {patients.map((p, idx) => (
                    <tr key={p.id} className="hover:bg-blue-50/30 transition-colors group">
                      <td className="py-3.5 px-4 text-center font-mono text-slate-400">
                        {String(idx + 1).padStart(2, '0')}
                      </td>
                      <td className="py-3.5 px-4 font-bold font-mono text-blue-700">
                        <Link href={`/patients/${p.id}/overview`} className="hover:underline">
                          {p.id}
                        </Link>
                      </td>
                      <td className="py-3.5 px-4 font-bold text-slate-900">
                        <Link href={`/patients/${p.id}/overview`} className="hover:text-blue-600 transition">
                          {p.name}
                        </Link>
                      </td>
                      <td className="py-3.5 px-4 text-slate-600">
                        {p.age} y / {p.gender}
                      </td>
                      <td className="py-3.5 px-4 font-semibold text-slate-800">{p.diabetesType}</td>
                      <td className="py-3.5 px-4 text-slate-600">{p.durationYears} years</td>
                      <td className="py-3.5 px-4 font-bold">
                        <span className={p.lastHba1c >= 8.0 ? 'text-red-600' : p.lastHba1c >= 7.0 ? 'text-amber-600' : 'text-emerald-600'}>
                          {p.lastHba1c}%
                        </span>
                        <span className="text-[10px] ml-1 text-slate-400">{p.hba1cDelta}</span>
                      </td>
                      <td className="py-3.5 px-4">
                        <span
                          className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${
                            p.riskLevel === 'High'
                              ? 'bg-rose-50 text-rose-700 border-rose-200'
                              : p.riskLevel === 'Moderate'
                              ? 'bg-amber-50 text-amber-700 border-amber-200'
                              : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                          }`}
                        >
                          {p.riskLevel}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 text-slate-600 max-w-xs truncate" title={p.keyAlert}>
                        {p.keyAlert}
                      </td>
                      <td className="py-3.5 px-4 text-slate-400">{p.lastUpdated}</td>
                      <td className="py-3.5 px-4 text-center">
                        <Link
                          href={`/patients/${p.id}/overview`}
                          className="inline-flex items-center gap-1 px-2.5 py-1 bg-slate-100 group-hover:bg-blue-600 group-hover:text-white rounded-lg text-slate-600 font-semibold transition"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          <span>View</span>
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination Ribbon */}
            <div className="p-4 border-t border-slate-200/90 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-slate-500">
              <p>
                Showing 1 – {patients.length} of {totalCount.toLocaleString()} patients
              </p>
              <div className="flex items-center gap-1 font-semibold">
                <button
                  type="button"
                  aria-label="Previous page"
                  className="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-100 disabled:opacity-40"
                  disabled
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>
                <button
                  type="button"
                  aria-label="Page 1"
                  className="px-3 py-1 rounded-lg bg-blue-600 text-white font-bold"
                >
                  1
                </button>
                <button
                  type="button"
                  aria-label="Page 2"
                  className="px-3 py-1 rounded-lg border border-slate-200 hover:bg-slate-100"
                >
                  2
                </button>
                <button
                  type="button"
                  aria-label="Page 3"
                  className="px-3 py-1 rounded-lg border border-slate-200 hover:bg-slate-100"
                >
                  3
                </button>
                <span className="px-1 text-slate-400">...</span>
                <button
                  type="button"
                  aria-label="Page 156"
                  className="px-3 py-1 rounded-lg border border-slate-200 hover:bg-slate-100"
                >
                  156
                </button>
                <button
                  type="button"
                  aria-label="Next page"
                  className="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-100"
                >
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </main>

        <StatutoryFooter />
      </div>
    </div>
  );
}
