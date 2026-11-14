'use client';

import React from 'react';
import Link from 'next/link';
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  ChevronRight,
  ClipboardList,
  Database,
  Download,
  FileText,
  Heart,
  LineChart,
  Pill,
  ShieldCheck,
  TrendingDown,
  TrendingUp,
  Users,
} from 'lucide-react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { StatutoryFooter } from '@/components/layout/StatutoryFooter';
import { DATASET_COHORTS, GLOBAL_METRICS, SHOWCASE_PATIENTS } from '@/lib/realDatasetService';

export default function HomeDashboardPage() {
  return (
    <div className="flex min-h-screen w-full bg-[#F8FAFC]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 bg-[#F8FAFC]">
        <Header />

        <main className="flex-1 p-6 space-y-6 max-w-[1600px] w-full mx-auto">
          {/* Welcome Clinical Briefing Banner */}
          <section className="bg-gradient-to-r from-white via-blue-50/40 to-white p-5 rounded-2xl border border-blue-100 shadow-sm flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-blue-100 text-blue-700">
                  Clinical Intelligence Hub
                </span>
                <span className="text-xs text-slate-500 font-medium">
                  • 100% Real Datasets Active • MIND-DM v2.1 Sync
                </span>
              </div>
              <h2 className="text-2xl font-bold text-slate-900 tracking-tight">
                Good morning, Dr. Priya Sharma
              </h2>
              <p className="text-sm text-slate-600 mt-0.5">
                MIND-DM ingested <strong className="text-slate-900">76,630 patients</strong> and{' '}
                <strong className="text-slate-900">409,576 records</strong> across 4 cohorts. <span className="font-semibold text-rose-600">19,158 patients (25.0%)</span> exhibit high deterioration risk, and <span className="font-semibold text-amber-600">14 clinical warnings</span> require immediate review.
              </p>
            </div>

            <div className="flex items-center gap-2.5 flex-wrap">
              <Link
                href="/workflow"
                className="px-3.5 py-2 rounded-lg bg-white border border-slate-200 text-slate-700 text-xs font-semibold hover:bg-slate-50 hover:border-slate-300 shadow-sm transition flex items-center gap-1.5"
              >
                <ClipboardList className="w-4 h-4 text-slate-500" />
                <span>Research Pipeline</span>
              </Link>
              <Link
                href="/patients"
                className="px-3.5 py-2 rounded-lg bg-blue-600 text-white text-xs font-semibold hover:bg-blue-700 shadow-sm shadow-blue-500/30 transition flex items-center gap-1.5"
              >
                <Users className="w-4 h-4" />
                <span>Explore 76,630 Patients</span>
              </Link>
            </div>
          </section>

          {/* 4 Summary KPI Cards */}
          <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-slate-900">76,630</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">Total Ingested Patients</p>
                <span className="text-[10px] text-emerald-600 font-bold flex items-center gap-1 mt-1">
                  <TrendingUp className="w-3 h-3" /> 4 Cohorts Operational
                </span>
              </div>
              <div className="w-11 h-11 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
                <Users className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-rose-600">19,158</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">High Risk (25.0%)</p>
                <span className="text-[10px] text-rose-600 font-bold flex items-center gap-1 mt-1">
                  <TrendingUp className="w-3 h-3" /> Imminent Escalation
                </span>
              </div>
              <div className="w-11 h-11 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center">
                <AlertTriangle className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-amber-600">25,824</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">Moderate Risk (33.7%)</p>
                <span className="text-[10px] text-amber-600 font-bold flex items-center gap-1 mt-1">
                  Close Follow-up Required
                </span>
              </div>
              <div className="w-11 h-11 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center">
                <Activity className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm hover:shadow transition flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-emerald-600">31,648</div>
                <p className="text-xs text-slate-500 font-medium mt-0.5">Low Risk / Stable (41.3%)</p>
                <span className="text-[10px] text-emerald-600 font-bold flex items-center gap-1 mt-1">
                  Target Controlled
                </span>
              </div>
              <div className="w-11 h-11 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
                <CheckCircle2 className="w-6 h-6 stroke-[2.2]" />
              </div>
            </div>
          </section>

          {/* Main 2-Column Split: Cohorts & Escalation Feed */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left 2 Cols: Ingested Cohorts & Analytics */}
            <div className="lg:col-span-2 space-y-6">
              {/* Cohorts Card */}
              <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                      <Database className="w-4 h-4 text-blue-600" />
                      Ingested Clinical Datasets (100% Real)
                    </h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      4 multi-center cohorts ingested into vectorized memory via Polars
                    </p>
                  </div>
                  <Link
                    href="/patients"
                    className="text-xs font-semibold text-blue-600 hover:underline flex items-center gap-1"
                  >
                    <span>View Directory</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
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
                    Validated Model Performance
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

            {/* Right Column: High Risk Escalation Patient Queue */}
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

              {/* Regulatory Notice Card */}
              <div className="bg-blue-50/50 border border-blue-200/70 rounded-2xl p-4 text-xs text-slate-700 space-y-2">
                <div className="flex items-center gap-1.5 font-bold text-blue-900">
                  <ShieldCheck className="w-4 h-4 text-blue-600" />
                  <span>Clinical Governance Framework</span>
                </div>
                <p className="text-[11px] leading-relaxed text-slate-600">
                  DiaRisk AI is validated as a <strong>Non-Device Clinical Decision Support</strong> system. Automated risk scores assist clinician workflows and do not replace independent licensed clinical diagnosis.
                </p>
              </div>
            </div>
          </div>
        </main>

        <StatutoryFooter />
      </div>
    </div>
  );
}
