'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import {
  Activity,
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  Brain,
  Calendar,
  CheckCircle2,
  Clock,
  Database,
  Download,
  FileCheck,
  FileText,
  Heart,
  Pill,
  RefreshCw,
  Shield,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';
import { RiskGauge } from '@/components/cards/RiskGauge';

export default function PatientInsightsPage({ params }: { params: { id: string } }) {
  const patientId = params.id;
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [timeWindow, setTimeWindow] = useState('Last 3 Months (May – Aug 2025)');
  const [trendMetric, setTrendMetric] = useState<'glucose' | 'hba1c' | 'risk'>('glucose');

  useEffect(() => {
    fetchPatientDetail(patientId).then((data) => {
      setPatient(data);
      setLoading(false);
    });
  }, [patientId]);

  if (loading || !patient) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="flex items-center gap-3 text-slate-500 font-medium">
          <RefreshCw className="w-5 h-5 animate-spin text-blue-600" />
          <span>Generating multi-modal AI clinical intelligence...</span>
        </div>
      </div>
    );
  }

  const contributingFactors = [
    { label: 'Glucose variability (CV)', value: 34, color: 'bg-rose-500', barBg: 'bg-rose-100' },
    { label: 'HbA1c trend (increasing)', value: 24, color: 'bg-blue-600', barBg: 'bg-blue-100' },
    { label: 'Medication adherence', value: 18, color: 'bg-blue-500', barBg: 'bg-blue-100' },
    { label: 'Recent mean glucose (↑)', value: 12, color: 'bg-sky-500', barBg: 'bg-sky-100' },
    { label: 'Data gaps / irregularity', value: 7, color: 'bg-indigo-400', barBg: 'bg-indigo-100' },
  ];

  return (
    <div className="space-y-6">
      {/* Page Title & Controls */}
      <section className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-purple-600 to-blue-600 text-white flex items-center justify-center shadow-sm">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-slate-900 tracking-tight">
                AI Insights — Integrated Clinical Intelligence
              </h1>
              <span className="text-[10px] bg-purple-50 text-purple-700 border border-purple-200 font-bold px-2 py-0.5 rounded-full">
                MIND-DM Fusion
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              AI-generated prognostic insights by jointly analyzing longitudinal health data, medication usage, and recent clinical trajectories.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <select
            value={timeWindow}
            onChange={(e) => setTimeWindow(e.target.value)}
            className="text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg px-3 py-2 shadow-xs focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option>Last 3 Months (May – Aug 2025)</option>
            <option>Last 6 Months</option>
            <option>Last 12 Months</option>
          </select>
          <button className="px-3.5 py-2 text-xs font-semibold rounded-lg bg-blue-600 hover:bg-blue-700 text-white shadow-sm shadow-blue-500/20 transition flex items-center gap-1.5">
            <Download className="w-3.5 h-3.5" />
            <span>Export Insights</span>
          </button>
        </div>
      </section>

      {/* Row 1: Key Insights | Overall Risk Assessment | Top Contributing Factors */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Key AI Insights (4 cols) */}
        <div className="lg:col-span-4 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-3.5 flex flex-col justify-between h-full">
          <div className="flex items-center gap-2">
            <Brain className="w-4 h-4 text-purple-600" />
            <h2 className="text-sm font-bold text-slate-900">Key AI Insights</h2>
          </div>

          <div className="space-y-2.5">
            {/* Insight 1 */}
            <div className="p-3 rounded-xl bg-rose-50/50 border border-rose-100 flex items-start justify-between gap-3">
              <div>
                <span className="text-xs font-bold text-slate-900 block">Higher Short-term Risk</span>
                <p className="text-[11px] text-slate-600 mt-0.5">
                  Increased probability of glycemic deterioration in next 14 days.
                </p>
              </div>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-rose-100 text-rose-700">
                High
              </span>
            </div>

            {/* Insight 2 */}
            <div className="p-3 rounded-xl bg-amber-50/50 border border-amber-100 flex items-start justify-between gap-3">
              <div>
                <span className="text-xs font-bold text-slate-900 block">Suboptimal Medication Response</span>
                <p className="text-[11px] text-slate-600 mt-0.5">
                  Limited improvement in glucose after last dose escalation (Mar 2025).
                </p>
              </div>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-100 text-amber-800">
                Moderate
              </span>
            </div>

            {/* Insight 3 */}
            <div className="p-3 rounded-xl bg-amber-50/50 border border-amber-100 flex items-start justify-between gap-3">
              <div>
                <span className="text-xs font-bold text-slate-900 block">Increased Glucose Variability</span>
                <p className="text-[11px] text-slate-600 mt-0.5">
                  ~22% higher than personal baseline standard deviation.
                </p>
              </div>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-100 text-amber-800">
                Moderate
              </span>
            </div>

            {/* Insight 4 */}
            <div className="p-3 rounded-xl bg-emerald-50/50 border border-emerald-100 flex items-start justify-between gap-3">
              <div>
                <span className="text-xs font-bold text-slate-900 block">Data Adequacy</span>
                <p className="text-[11px] text-slate-600 mt-0.5">
                  Sufficient and high-fidelity recent records for inference.
                </p>
              </div>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800">
                Good
              </span>
            </div>
          </div>
        </div>

        {/* Overall Risk Assessment Gauge (4 cols) */}
        <div className="lg:col-span-4 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between h-full">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
              Overall Risk Assessment
            </span>
            <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-rose-50 text-rose-600 border border-rose-200">
              High Risk
            </span>
          </div>

          <div className="my-auto py-2">
            <RiskGauge
              score={patient.riskPercent}
              category={patient.riskCategory}
            />
          </div>

          <div className="grid grid-cols-2 gap-3 pt-3 border-t border-slate-100 text-xs">
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Prediction Horizon</span>
              <span className="font-bold text-slate-800">14 Days</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Model Version</span>
              <span className="font-bold text-slate-800">MIND-DM v2.1</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Model Confidence</span>
              <span className="font-bold text-emerald-600">0.81 (High)</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Data Status</span>
              <span className="font-bold text-blue-600">Sufficient</span>
            </div>
          </div>
        </div>

        {/* Top Contributing Factors (4 cols) */}
        <div className="lg:col-span-4 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4 flex flex-col justify-between h-full">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="w-4 h-4 text-blue-600" />
              <h2 className="text-sm font-bold text-slate-900">Top Contributing Factors</h2>
            </div>
            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">
              TreeSHAP Weights
            </span>
          </div>

          <div className="space-y-3.5">
            {contributingFactors.map((item, idx) => (
              <div key={idx} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="font-semibold text-slate-700">{item.label}</span>
                  <span className="font-bold text-slate-900">{item.value}%</span>
                </div>
                <div className={`w-full ${item.barBg} rounded-full h-2 overflow-hidden`}>
                  <div
                    className={`${item.color} h-2 rounded-full transition-all duration-500`}
                    style={{ width: `${item.value * 2.5}%` }}
                  ></div>
                </div>
              </div>
            ))}
          </div>

          <p className="text-[11px] text-slate-400 italic pt-2 border-t border-slate-100">
            SHAP explanation computed over 90-day multi-modal sequence windows.
          </p>
        </div>
      </section>

      {/* Row 2: Patient Trend & AI Context (8 cols) + AI Summary (4 cols) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Patient Trend & AI Context Dual Chart (8 cols) */}
        <div className="lg:col-span-8 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-blue-600" />
              <h2 className="text-sm font-bold text-slate-900">Patient Trend & AI Context</h2>
            </div>

            <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-lg text-xs font-semibold">
              <button
                onClick={() => setTrendMetric('glucose')}
                className={`px-3 py-1 rounded-md transition ${
                  trendMetric === 'glucose'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Glucose
              </button>
              <button
                onClick={() => setTrendMetric('hba1c')}
                className={`px-3 py-1 rounded-md transition ${
                  trendMetric === 'hba1c'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                HbA1c
              </button>
              <button
                onClick={() => setTrendMetric('risk')}
                className={`px-3 py-1 rounded-md transition ${
                  trendMetric === 'risk'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Risk (AI)
              </button>
            </div>
          </div>

          {/* SVG Dual Trend Visualization */}
          <div className="h-64 w-full bg-slate-50/70 rounded-xl p-4 border border-slate-100 flex flex-col justify-between">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <div className="flex items-center gap-4">
                <span className="flex items-center gap-1.5 font-bold text-blue-600">
                  <span className="w-2.5 h-2.5 rounded-full bg-blue-600"></span> Glucose (mean, mg/dL)
                </span>
                <span className="flex items-center gap-1.5 font-bold text-purple-600">
                  <span className="w-2.5 h-2.5 rounded-full bg-purple-600"></span> Predicted Risk (%)
                </span>
              </div>
              <span className="font-mono text-[11px] text-slate-400">May 2025 → Aug 2025</span>
            </div>

            <div className="h-44 w-full relative">
              <svg className="w-full h-full" viewBox="0 0 600 160">
                {/* Horizontal reference lines */}
                <line x1="0" y1="30" x2="600" y2="30" stroke="#E2E8F0" strokeDasharray="3 3" />
                <line x1="0" y1="80" x2="600" y2="80" stroke="#E2E8F0" strokeDasharray="3 3" />
                <line x1="0" y1="130" x2="600" y2="130" stroke="#E2E8F0" strokeDasharray="3 3" />

                {/* Left Y Axis Labels */}
                <text x="5" y="34" fill="#94A3B8" fontSize="10">220</text>
                <text x="5" y="84" fill="#94A3B8" fontSize="10">180</text>
                <text x="5" y="134" fill="#94A3B8" fontSize="10">140</text>

                {/* Right Y Axis Labels */}
                <text x="575" y="34" fill="#94A3B8" fontSize="10">100%</text>
                <text x="575" y="84" fill="#94A3B8" fontSize="10">60%</text>
                <text x="575" y="134" fill="#94A3B8" fontSize="10">20%</text>

                {/* Glucose Curve (Blue) */}
                <path
                  d="M 40 120 Q 120 100, 200 85 T 360 80 T 520 45"
                  fill="none"
                  stroke="#2563EB"
                  strokeWidth="2.5"
                />

                {/* Risk Curve (Purple) */}
                <path
                  d="M 40 140 Q 120 130, 200 115 T 360 90 T 520 50"
                  fill="none"
                  stroke="#9333EA"
                  strokeWidth="2.5"
                />

                {/* Data Points */}
                <circle cx="40" cy="120" r="4" fill="#FFFFFF" stroke="#2563EB" strokeWidth="2" />
                <circle cx="200" cy="85" r="4" fill="#FFFFFF" stroke="#2563EB" strokeWidth="2" />
                <circle cx="360" cy="80" r="4" fill="#FFFFFF" stroke="#2563EB" strokeWidth="2" />
                <circle cx="520" cy="45" r="4" fill="#FFFFFF" stroke="#2563EB" strokeWidth="2" />

                <circle cx="40" cy="140" r="4" fill="#FFFFFF" stroke="#9333EA" strokeWidth="2" />
                <circle cx="200" cy="115" r="4" fill="#FFFFFF" stroke="#9333EA" strokeWidth="2" />
                <circle cx="360" cy="90" r="4" fill="#FFFFFF" stroke="#9333EA" strokeWidth="2" />
                <circle cx="520" cy="50" r="4" fill="#FFFFFF" stroke="#9333EA" strokeWidth="2" />
              </svg>
            </div>

            <div className="flex justify-between text-[11px] text-slate-400 font-mono px-6">
              <span>May 2025</span>
              <span>Jun 2025</span>
              <span>Jul 2025</span>
              <span>Aug 2025</span>
            </div>
          </div>
        </div>

        {/* AI Summary (Clinical Interpretation) (4 cols) */}
        <div className="lg:col-span-4 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4 flex flex-col justify-between h-full">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-purple-50 text-purple-600 rounded-lg">
              <FileText className="w-4 h-4" />
            </div>
            <h2 className="text-sm font-bold text-slate-900">AI Summary (Clinical Interpretation)</h2>
          </div>

          <div className="p-4 bg-purple-50/40 rounded-xl border border-purple-100 text-xs text-purple-950 leading-relaxed font-medium">
            The model indicates a high short-term risk (72%) of glycemic deterioration, driven by increased glucose variability and a slightly worsening HbA1c trend. The recent medication change has shown limited response, and continued monitoring with clinical review is advised.
          </div>

          <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs space-y-1.5">
            <span className="font-bold text-slate-800 block">Prognostic Recommendation:</span>
            <p className="text-slate-600 leading-normal">
              Prompt adjuvant pharmacotherapy initiation (SGLT2i / GLP-1 RA) is projected to decrease 14-day risk to &lt;35%.
            </p>
          </div>

          <Link
            href={`/patients/${patientId}/care-plan`}
            className="w-full py-2.5 px-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs rounded-xl shadow-xs transition flex items-center justify-center gap-2"
          >
            <span>Proceed to Care Plan Protocol</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </section>

      {/* Row 3: Recommended Actions (AI-Guided) & Rationale & Evidence */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Recommended Actions (6 cols) */}
        <div className="lg:col-span-6 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-emerald-50 text-emerald-600 rounded-lg">
              <CheckCircle2 className="w-4 h-4" />
            </div>
            <h2 className="text-sm font-bold text-slate-900">Recommended Actions (AI-Guided)</h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
              <div className="flex items-center gap-1.5 font-bold text-slate-900 mb-1">
                <Pill className="w-3.5 h-3.5 text-blue-600" />
                <span>Review Medication</span>
              </div>
              <p className="text-slate-600 leading-snug">
                Assess current regimen and consider SGLT2i add-on.
              </p>
            </div>

            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
              <div className="flex items-center gap-1.5 font-bold text-slate-900 mb-1">
                <Activity className="w-3.5 h-3.5 text-purple-600" />
                <span>Monitor Trend</span>
              </div>
              <p className="text-slate-600 leading-snug">
                Continue close glucose monitoring for next 2 weeks.
              </p>
            </div>

            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
              <div className="flex items-center gap-1.5 font-bold text-slate-900 mb-1">
                <Calendar className="w-3.5 h-3.5 text-emerald-600" />
                <span>Clinical Review</span>
              </div>
              <p className="text-slate-600 leading-snug">
                Schedule follow-up visit within 14 days.
              </p>
            </div>
          </div>
        </div>

        {/* Rationale & Evidence (6 cols) */}
        <div className="lg:col-span-6 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-3">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-blue-50 text-blue-600 rounded-lg">
              <Database className="w-4 h-4" />
            </div>
            <h2 className="text-sm font-bold text-slate-900">Rationale & Grounded Evidence</h2>
          </div>

          <ul className="space-y-2 text-xs text-slate-700">
            <li className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" />
              <span>Based on longitudinal analysis of last 3 months of multimodal CGM and EHR data.</span>
            </li>
            <li className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" />
              <span>Medication and glucose trends analysed jointly through time-lagged temporal attention.</span>
            </li>
            <li className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" />
              <span>Prediction supported by model confidence of 0.81 and verified data quality index (85%).</span>
            </li>
          </ul>
        </div>
      </section>
    </div>
  );
}
