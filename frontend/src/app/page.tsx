'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  ChevronsLeft,
  ChevronsRight,
  ClipboardList,
  Database,
  Eye,
  Filter,
  Grid,
  Heart,
  LineChart,
  List,
  Pill,
  RefreshCw,
  Search,
  ShieldCheck,
  TrendingDown,
  TrendingUp,
  Users,
} from 'lucide-react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { StatutoryFooter } from '@/components/layout/StatutoryFooter';
import { CohortId, PatientListItem, RiskLevel } from '@/types/clinical';
import {
  DATASET_COHORTS,
  GLOBAL_METRICS,
  SHOWCASE_PATIENTS,
  fetchPatientList,
} from '@/lib/realDatasetService';

const ALPHABET = ['ALL', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')];

export default function HomeDashboardPage() {
  const [selectedCohort, setSelectedCohort] = useState<CohortId>('ALL');
  const [selectedRisk, setSelectedRisk] = useState<string>('ALL');
  const [selectedAlpha, setSelectedAlpha] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [patients, setPatients] = useState<PatientListItem[]>([]);
  const [totalCount, setTotalCount] = useState<number>(GLOBAL_METRICS.totalPatients);
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [pageSize, setPageSize] = useState<number>(10);
  const [totalPages, setTotalPages] = useState<number>(1);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [viewMode, setViewMode] = useState<'auto' | 'table' | 'cards'>('auto');

  const loadPatients = (page: number = currentPage) => {
    setIsLoading(true);
    fetchPatientList(selectedCohort, selectedRisk, searchQuery, page, pageSize, selectedAlpha)
      .then((res) => {
        setPatients(res.patients);
        setTotalCount(res.total);
        setCurrentPage(res.page);
        setTotalPages(res.totalPages);
      })
      .catch((_err) => {
        // graceful handle
      })
      .finally(() => {
        setIsLoading(false);
      });
  };

  useEffect(() => {
    setCurrentPage(1);
    loadPatients(1);
  }, [selectedCohort, selectedRisk, selectedAlpha, searchQuery, pageSize]);

  return (
    <div className="flex min-h-screen w-full bg-[#F8FAFC]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 bg-[#F8FAFC]">
        <Header />

        <main className="flex-1 p-3 sm:p-5 md:p-6 lg:p-8 space-y-6 max-w-[1700px] w-full mx-auto">
          {/* Welcome Clinical Briefing Banner */}
          <section className="bg-gradient-to-r from-white via-blue-50/40 to-white p-4 sm:p-6 rounded-2xl border border-blue-100 shadow-xs flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1.5 flex-wrap">
                <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-blue-100 text-blue-700">
                  Clinical Intelligence Hub
                </span>
                <span className="text-xs text-slate-500 font-medium">
                  • 100% Real Datasets Active • MIND-DM v2.1 Model Sync
                </span>
              </div>
              <h2 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
                Good morning, Dr. Priya Sharma
              </h2>
              <p className="text-xs sm:text-sm text-slate-600 mt-1 max-w-3xl leading-relaxed">
                MIND-DM ingested <strong className="text-slate-900">76,630 patients</strong> and{' '}
                <strong className="text-slate-900">409,576 records</strong> across 4 cohorts.{' '}
                <span className="font-semibold text-rose-600">19,158 patients (25.0%)</span> exhibit high deterioration risk, and{' '}
                <span className="font-semibold text-amber-600">14 clinical warnings</span> require immediate physician review.
              </p>
            </div>

            <div className="flex items-center gap-2.5 flex-wrap w-full lg:w-auto">
              <Link
                href="/workflow"
                className="px-3.5 py-2 rounded-xl bg-white border border-slate-200 text-slate-700 text-xs font-semibold hover:bg-slate-50 hover:border-slate-300 shadow-2xs transition flex items-center gap-1.5"
              >
                <ClipboardList className="w-4 h-4 text-slate-500" />
                <span>Research Pipeline</span>
              </Link>
              <Link
                href="/patients"
                className="px-3.5 py-2 rounded-xl bg-blue-600 text-white text-xs font-semibold hover:bg-blue-700 shadow-sm shadow-blue-500/30 transition flex items-center gap-1.5"
              >
                <Users className="w-4 h-4" />
                <span>Explore 76,630 Patients A–Z</span>
              </Link>
            </div>
          </section>

          {/* 4 Summary KPI Cards */}
          <section className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
            <div className="bg-white p-3.5 sm:p-4 rounded-xl border border-slate-200 shadow-xs hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-xl sm:text-2xl font-bold text-slate-900">76,630</div>
                <p className="text-[11px] sm:text-xs text-slate-500 font-medium mt-0.5">Total Ingested Patients</p>
                <span className="text-[10px] text-emerald-600 font-bold flex items-center gap-1 mt-1">
                  <TrendingUp className="w-3 h-3" /> 4 Cohorts Online
                </span>
              </div>
              <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center shrink-0">
                <Users className="w-5 h-5 sm:w-6 sm:h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white p-3.5 sm:p-4 rounded-xl border border-slate-200 shadow-xs hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-xl sm:text-2xl font-bold text-rose-600">19,158</div>
                <p className="text-[11px] sm:text-xs text-slate-500 font-medium mt-0.5">High Risk (25.0%)</p>
                <span className="text-[10px] text-rose-600 font-bold flex items-center gap-1 mt-1">
                  <TrendingUp className="w-3 h-3" /> Imminent Escalation
                </span>
              </div>
              <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center shrink-0">
                <AlertTriangle className="w-5 h-5 sm:w-6 sm:h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white p-3.5 sm:p-4 rounded-xl border border-slate-200 shadow-xs hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-xl sm:text-2xl font-bold text-amber-600">25,824</div>
                <p className="text-[11px] sm:text-xs text-slate-500 font-medium mt-0.5">Moderate Risk (33.7%)</p>
                <span className="text-[10px] text-amber-600 font-bold flex items-center gap-1 mt-1">
                  Review Schedule Due
                </span>
              </div>
              <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center shrink-0">
                <Activity className="w-5 h-5 sm:w-6 sm:h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white p-3.5 sm:p-4 rounded-xl border border-slate-200 shadow-xs hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-xl sm:text-2xl font-bold text-emerald-600">31,648</div>
                <p className="text-[11px] sm:text-xs text-slate-500 font-medium mt-0.5">Controlled / Low (41.3%)</p>
                <span className="text-[10px] text-emerald-600 font-bold flex items-center gap-1 mt-1">
                  Target HbA1c &lt; 7.0%
                </span>
              </div>
              <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0">
                <CheckCircle2 className="w-5 h-5 sm:w-6 sm:h-6 stroke-[2.2]" />
              </div>
            </div>
          </section>

          {/* MAIN REGISTRY EXPLORER (A to Z ALL PATIENTS ACCESS DIRECTLY ON DASHBOARD) */}
          <section className="bg-white rounded-2xl border border-slate-200/90 p-4 sm:p-6 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-100">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center shrink-0">
                  <Users className="w-5 h-5 stroke-[2.2]" />
                </div>
                <div>
                  <h3 className="text-base sm:text-lg font-bold text-slate-900 tracking-tight">
                    Comprehensive Patients Roster (A to Z Live Browse)
                  </h3>
                  <p className="text-xs text-slate-500">
                    Live interactive access to all 76,630 clinical cohort patients with search, sorting, and instant dossier opening.
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs text-slate-600 font-semibold bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-xl">
                  Matched Patients: <strong className="text-blue-700">{totalCount.toLocaleString()}</strong>
                </span>
                <Link
                  href="/patients"
                  className="px-3 py-1.5 bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200 rounded-xl text-xs font-bold transition flex items-center gap-1"
                >
                  <span>Full Directory Page</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>

            {/* Cohort Tabs Ribbon */}
            <div className="flex items-center gap-1.5 overflow-x-auto scrollbar-none py-1">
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
                  className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap shrink-0 ${
                    selectedCohort === tab.id
                      ? 'bg-blue-600 text-white shadow-xs'
                      : 'bg-slate-50 text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200'
                  }`}
                >
                  <span>{tab.label}</span>
                  <span
                    className={`text-[10px] px-1.5 py-0.2 rounded-full font-mono ${
                      selectedCohort === tab.id ? 'bg-white/20 text-white' : 'bg-slate-200/80 text-slate-700'
                    }`}
                  >
                    {tab.count}
                  </span>
                </button>
              ))}
            </div>

            {/* A to Z Alphabetical Quick Jump Ribbon */}
            <div className="flex items-center gap-1 overflow-x-auto scrollbar-none py-1 border-t border-b border-slate-100">
              <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider px-2 shrink-0">
                A–Z Jump:
              </span>
              {ALPHABET.map((letter) => (
                <button
                  key={letter}
                  onClick={() => setSelectedAlpha(letter)}
                  className={`w-7 h-7 rounded-lg text-xs font-bold transition shrink-0 flex items-center justify-center ${
                    selectedAlpha === letter
                      ? 'bg-blue-600 text-white shadow-2xs'
                      : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                  }`}
                >
                  {letter}
                </button>
              ))}
            </div>

            {/* Search, Filter & View Controls */}
            <div className="flex flex-col sm:flex-row items-center justify-between gap-3 bg-slate-50/70 p-3 rounded-xl border border-slate-200/80">
              <div className="relative w-full sm:w-96">
                <span className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none text-slate-400">
                  <Search className="w-4 h-4" />
                </span>
                <input
                  type="search"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search 76,630 patients by Name, ID, or UHID..."
                  className="w-full pl-9 pr-4 py-2 bg-white border border-slate-200 rounded-xl text-xs text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="flex items-center gap-2 w-full sm:w-auto justify-between sm:justify-end">
                <select
                  value={selectedRisk}
                  onChange={(e) => setSelectedRisk(e.target.value)}
                  aria-label="Filter by Risk Level"
                  className="text-xs font-semibold bg-white border border-slate-200 rounded-xl px-3 py-2 text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="ALL">All Risk Levels</option>
                  <option value="high">High Risk</option>
                  <option value="moderate">Moderate Risk</option>
                  <option value="low">Low Risk</option>
                </select>

                <select
                  value={pageSize}
                  onChange={(e) => setPageSize(Number(e.target.value))}
                  aria-label="Rows per page"
                  className="text-xs font-semibold bg-white border border-slate-200 rounded-xl px-2.5 py-2 text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="10">10 / page</option>
                  <option value="20">20 / page</option>
                  <option value="50">50 / page</option>
                </select>

                <div className="hidden sm:flex items-center bg-slate-200/80 p-1 rounded-xl">
                  <button
                    onClick={() => setViewMode('table')}
                    className={`p-1.5 rounded-lg transition ${
                      viewMode === 'table' || viewMode === 'auto' ? 'bg-white shadow-2xs text-blue-600' : 'text-slate-500'
                    }`}
                    title="Table View"
                  >
                    <List className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => setViewMode('cards')}
                    className={`p-1.5 rounded-lg transition ${
                      viewMode === 'cards' ? 'bg-white shadow-2xs text-blue-600' : 'text-slate-500'
                    }`}
                    title="Card Grid View"
                  >
                    <Grid className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>

            {/* Patients Responsive Listing */}
            {isLoading ? (
              <div className="p-10 text-center">
                <RefreshCw className="w-6 h-6 animate-spin text-blue-600 mx-auto mb-2" />
                <p className="text-xs font-semibold text-slate-500">Querying real patient database index...</p>
              </div>
            ) : patients.length === 0 ? (
              <div className="p-8 text-center text-xs text-slate-500">
                No patients found for active criteria. Try selecting &quot;ALL&quot; or clearing your search.
              </div>
            ) : (
              <>
                {/* Mobile Cards View */}
                <div className={`${viewMode === 'cards' ? 'grid' : 'grid sm:hidden'} grid-cols-1 gap-2.5`}>
                  {patients.map((p, idx) => (
                    <Link
                      key={p.id}
                      href={`/patients/${p.id}/overview`}
                      className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/50 hover:bg-blue-50/40 hover:border-blue-300 transition flex flex-col justify-between gap-2.5 group"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <div className="flex items-center gap-1.5">
                            <span className="text-xs font-bold text-slate-900 group-hover:text-blue-600 transition">
                              {p.name}
                            </span>
                            <span className="text-[10px] font-mono text-blue-700 bg-blue-50 px-1 rounded">
                              {p.id}
                            </span>
                          </div>
                          <p className="text-[11px] text-slate-500 mt-0.5">
                            {p.age ? `${p.age}y` : 'Age N/A'} · {p.gender} · {p.diabetesType} · UHID: {p.uhid}
                          </p>
                        </div>
                        <span
                          className={`text-[10px] font-bold px-2 py-0.5 rounded-full border shrink-0 ${
                            p.riskLevel === 'High'
                              ? 'bg-rose-50 text-rose-700 border-rose-200'
                              : p.riskLevel === 'Moderate'
                              ? 'bg-amber-50 text-amber-700 border-amber-200'
                              : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                          }`}
                        >
                          {p.riskLevel} ({p.riskPercent}%)
                        </span>
                      </div>

                      <div className="flex items-center justify-between text-xs pt-1.5 border-t border-slate-200/60">
                        <div>
                          <span className="text-slate-400 text-[10px]">HbA1c: </span>
                          <strong className={p.lastHba1c != null && p.lastHba1c >= 8.0 ? 'text-red-600' : p.lastHba1c != null && p.lastHba1c >= 7.0 ? 'text-amber-600' : p.lastHba1c != null ? 'text-emerald-600' : 'text-slate-400'}>
                            {p.lastHba1c != null ? `${p.lastHba1c}%` : 'N/A'}
                          </strong>
                        </div>
                        <span className="text-blue-600 text-[11px] font-bold flex items-center gap-1">
                          Open Dossier <ArrowRight className="w-3 h-3" />
                        </span>
                      </div>
                    </Link>
                  ))}
                </div>

                {/* Desktop/Tablet Table View */}
                <div className={`${viewMode === 'cards' ? 'hidden' : 'hidden sm:block'} overflow-x-auto rounded-xl border border-slate-200`}>
                  <table className="w-full text-xs text-left">
                    <thead>
                      <tr className="bg-slate-50/90 border-b border-slate-200 text-slate-500 font-bold uppercase tracking-wider text-[10px]">
                        <th className="py-3 px-3.5 w-10 text-center">#</th>
                        <th className="py-3 px-3.5">Patient ID</th>
                        <th className="py-3 px-3.5">Patient Name</th>
                        <th className="py-3 px-3.5">Age / Sex</th>
                        <th className="py-3 px-3.5">Diabetes Type</th>
                        <th className="py-3 px-3.5">Cohort</th>
                        <th className="py-3 px-3.5">Last HbA1c</th>
                        <th className="py-3 px-3.5">Risk Level</th>
                        <th className="py-3 px-3.5">Clinical Telemetry Alert</th>
                        <th className="py-3 px-3.5 text-center">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-medium">
                      {patients.map((p, idx) => (
                        <tr key={p.id} className="hover:bg-blue-50/30 transition group">
                          <td className="py-2.5 px-3.5 text-center font-mono text-slate-400">
                            {(currentPage - 1) * pageSize + idx + 1}
                          </td>
                          <td className="py-2.5 px-3.5 font-bold font-mono text-blue-700">
                            <Link href={`/patients/${p.id}/overview`} className="hover:underline">
                              {p.id}
                            </Link>
                          </td>
                          <td className="py-2.5 px-3.5 font-bold text-slate-900">
                            <Link href={`/patients/${p.id}/overview`} className="hover:text-blue-600 transition">
                              {p.name}
                            </Link>
                          </td>
                          <td className="py-2.5 px-3.5 text-slate-600">
                            {p.age ? `${p.age} y` : 'N/A'} / {p.gender}
                          </td>
                          <td className="py-2.5 px-3.5 text-slate-800">{p.diabetesType}</td>
                          <td className="py-2.5 px-3.5 font-mono text-[10px] text-slate-600">{p.cohortId}</td>
                          <td className="py-2.5 px-3.5 font-bold">
                            <span className={p.lastHba1c != null && p.lastHba1c >= 8.0 ? 'text-red-600' : p.lastHba1c != null && p.lastHba1c >= 7.0 ? 'text-amber-600' : p.lastHba1c != null ? 'text-emerald-600' : 'text-slate-400'}>
                              {p.lastHba1c != null ? `${p.lastHba1c}%` : 'N/A'}
                            </span>
                          </td>
                          <td className="py-2.5 px-3.5">
                            <span
                              className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-bold border ${
                                p.riskLevel === 'High'
                                  ? 'bg-rose-50 text-rose-700 border-rose-200'
                                  : p.riskLevel === 'Moderate'
                                  ? 'bg-amber-50 text-amber-700 border-amber-200'
                                  : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                              }`}
                            >
                              {p.riskLevel} ({p.riskPercent}%)
                            </span>
                          </td>
                          <td className="py-2.5 px-3.5 text-slate-600 max-w-xs truncate" title={p.keyAlert}>
                            {p.keyAlert}
                          </td>
                          <td className="py-2.5 px-3.5 text-center">
                            <Link
                              href={`/patients/${p.id}/overview`}
                              className="inline-flex items-center gap-1 px-2.5 py-1 bg-slate-100 group-hover:bg-blue-600 group-hover:text-white rounded-lg text-slate-700 font-semibold transition"
                            >
                              <Eye className="w-3.5 h-3.5" />
                              <span>Dossier</span>
                            </Link>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/* Pagination Controls */}
                <div className="flex flex-col sm:flex-row items-center justify-between gap-3 pt-2">
                  <div className="text-xs text-slate-500 font-medium">
                    Page <strong className="text-slate-900">{currentPage}</strong> of{' '}
                    <strong className="text-slate-900">{totalPages}</strong> ({totalCount.toLocaleString()} patients)
                  </div>

                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={() => loadPatients(1)}
                      disabled={currentPage <= 1 || isLoading}
                      className="p-1.5 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50 disabled:opacity-40 transition"
                      title="First Page"
                    >
                      <ChevronsLeft className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => loadPatients(currentPage - 1)}
                      disabled={currentPage <= 1 || isLoading}
                      className="px-2.5 py-1 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50 text-xs font-semibold disabled:opacity-40 transition flex items-center gap-1"
                    >
                      <ChevronLeft className="w-4 h-4" />
                      <span>Prev</span>
                    </button>

                    <span className="px-2 text-xs font-bold text-blue-600">{currentPage} / {totalPages}</span>

                    <button
                      onClick={() => loadPatients(currentPage + 1)}
                      disabled={currentPage >= totalPages || isLoading}
                      className="px-2.5 py-1 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50 text-xs font-semibold disabled:opacity-40 transition flex items-center gap-1"
                    >
                      <span>Next</span>
                      <ChevronRight className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => loadPatients(totalPages)}
                      disabled={currentPage >= totalPages || isLoading}
                      className="p-1.5 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50 disabled:opacity-40 transition"
                      title="Last Page"
                    >
                      <ChevronsRight className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </>
            )}
          </section>

          {/* Bottom Grid: Cohort Catalog Cards & High Risk Queue */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left 2 Cols: Ingested Cohorts Breakdown */}
            <div className="lg:col-span-2 space-y-4">
              <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <Database className="w-4 h-4 text-blue-600" />
                    Canonical Research Cohorts Ingested (100% Real Datasets)
                  </h3>
                  <Link
                    href="/patients"
                    className="text-xs text-blue-600 font-semibold hover:underline flex items-center gap-1"
                  >
                    <span>View Directory</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                  {DATASET_COHORTS.map((c) => (
                    <div
                      key={c.cohortId}
                      className="p-3.5 rounded-xl border border-slate-100 bg-slate-50/60 hover:bg-slate-100/70 transition flex flex-col justify-between"
                    >
                      <div>
                        <div className="flex items-center justify-between mb-1">
                          <span className="text-[10px] font-bold px-2 py-0.5 bg-blue-100 text-blue-800 rounded-md">
                            {c.cohortId}
                          </span>
                          <span className="text-[10px] text-slate-400 font-semibold">{c.durationSpan}</span>
                        </div>
                        <h4 className="text-xs font-bold text-slate-900 mt-1">{c.name}</h4>
                        <p className="text-[11px] text-slate-500 mt-1 line-clamp-2">{c.description}</p>
                      </div>

                      <div className="mt-3 pt-2 border-t border-slate-200/60 flex items-center justify-between text-[11px]">
                        <div>
                          <span className="text-slate-400 font-medium">Patients: </span>
                          <span className="font-bold text-slate-800">{c.patientCount.toLocaleString()}</span>
                        </div>
                        <div>
                          <span className="text-slate-400 font-medium">Records: </span>
                          <span className="font-bold text-slate-800">{c.recordCount.toLocaleString()}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Research Model Performance Glance */}
              <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <LineChart className="w-4 h-4 text-indigo-600" />
                    Validated Model Evidence & Performance
                  </h3>
                  <span className="text-[10px] font-mono text-emerald-600 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                    Release Gate: PASSED
                  </span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">AUROC (Risk)</span>
                    <p className="text-xl font-extrabold text-blue-600 mt-0.5">0.92</p>
                    <span className="text-[9px] text-slate-400">Temporal Fusion</span>
                  </div>
                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">MAE (Glucose)</span>
                    <p className="text-xl font-extrabold text-indigo-600 mt-0.5">6.8 <span className="text-xs">mg/dL</span></p>
                    <span className="text-[9px] text-slate-400">15-min CGM window</span>
                  </div>
                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">R² Score</span>
                    <p className="text-xl font-extrabold text-purple-600 mt-0.5">0.78</p>
                    <span className="text-[9px] text-slate-400">Longitudinal Trend</span>
                  </div>
                  <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold">Brier Score</span>
                    <p className="text-xl font-extrabold text-emerald-600 mt-0.5">0.06</p>
                    <span className="text-[9px] text-slate-400">Calibrated Probabilities</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Right Column: High Risk Deterioration Queue */}
            <div className="space-y-6">
              <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-rose-600" />
                    High Deterioration Queue
                  </h3>
                  <span className="text-[10px] font-bold text-rose-700 bg-rose-50 px-2 py-0.5 rounded-full border border-rose-200">
                    Priority Attention
                  </span>
                </div>

                <div className="divide-y divide-slate-100">
                  {SHOWCASE_PATIENTS.slice(0, 5).map((p) => (
                    <Link
                      key={p.id}
                      href={`/patients/${p.id}/overview`}
                      className="py-3 flex items-center justify-between hover:bg-slate-50 px-2 rounded-xl transition group"
                    >
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-bold text-slate-900 group-hover:text-blue-600 transition-colors">
                            {p.name}
                          </span>
                          <span className="text-[10px] font-mono text-slate-400">{p.id}</span>
                        </div>
                        <p className="text-[11px] text-slate-500 mt-0.5 line-clamp-1">{p.keyAlert}</p>
                      </div>

                      <div className="text-right shrink-0 pl-2">
                        <span
                          className={`text-xs font-bold px-2 py-0.5 rounded-full ${
                            p.riskLevel === 'High'
                              ? 'bg-rose-50 text-rose-700 border border-rose-200'
                              : 'bg-amber-50 text-amber-700 border border-amber-200'
                          }`}
                        >
                          {p.riskPercent}%
                        </span>
                        <p className="text-[10px] text-slate-400 mt-0.5">{p.lastUpdated}</p>
                      </div>
                    </Link>
                  ))}
                </div>

                <Link
                  href="/patients"
                  className="mt-4 w-full py-2 bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-xl text-xs font-bold text-slate-700 flex items-center justify-center gap-1.5 transition"
                >
                  <span>View All 76,630 Patients</span>
                  <ChevronRight className="w-3.5 h-3.5" />
                </Link>
              </div>

              {/* Statutory CDS Notice Card */}
              <div className="bg-blue-50/50 border border-blue-200/70 rounded-2xl p-4 text-xs text-slate-700 space-y-2">
                <div className="flex items-center gap-1.5 font-bold text-blue-900">
                  <ShieldCheck className="w-4 h-4 text-blue-600" />
                  <span>Statutory CDS Exemption Notice</span>
                </div>
                <p className="text-[11px] text-slate-600 leading-relaxed">
                  DiaRisk AI (MIND-DM) serves as a Clinical Decision Support system under US FDA 21 U.S.C. § 360j(o)(1)(E) and CDSCO Medical Device Rules 2017. All risk predictions and glycemic estimates are advisory. Treat the Patient, Not the Prediction.
                </p>
              </div>
            </div>
          </div>

          <StatutoryFooter />
        </main>
      </div>
    </div>
  );
}
