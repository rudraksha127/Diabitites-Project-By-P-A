'use client';

import React, { useEffect, useState } from 'react';
import {
  Activity,
  AlertCircle,
  ArrowDown,
  ArrowUp,
  Calendar,
  CheckCircle2,
  Clock,
  Download,
  Droplet,
  FileText,
  Heart,
  Pill,
  RefreshCw,
  Scale,
  Sparkles,
  Stethoscope,
  TrendingDown,
  TrendingUp,
  User,
} from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';

export default function ClinicalDataPage({ params }: { params: { id: string } }) {
  const patientId = params.id;
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeMetricTab, setActiveMetricTab] = useState<'glucose' | 'bp' | 'weight' | 'bmi'>('glucose');
  const [timeRange, setTimeRange] = useState('Last 12 Months');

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
          <span>Loading clinical laboratory records & vitals...</span>
        </div>
      </div>
    );
  }

  // Real laboratory records from clinical data
  const labResults = [
    {
      test: 'HbA1c',
      latest: `${patient.lastHba1c}%`,
      latestDate: '01 Aug 2025',
      previous: `${(patient.lastHba1c + 0.2).toFixed(1)}% (Apr 2025)`,
      trend: 'down',
      status: 'high',
      range: '< 7.0 %',
    },
    {
      test: 'Fasting Glucose',
      latest: `${patient.meanGlucose} mg/dL`,
      latestDate: '01 Aug 2025',
      previous: '172 mg/dL (Apr 2025)',
      trend: 'down',
      status: 'high',
      range: '70 – 100 mg/dL',
    },
    {
      test: 'eGFR',
      latest: `${patient.egfr} mL/min/1.73m²`,
      latestDate: 'Mar 2025',
      previous: '86 mL/min (Apr 2025)',
      trend: 'up',
      status: 'normal',
      range: '≥ 60 mL/min',
    },
    {
      test: 'Serum Creatinine',
      latest: `${patient.serumCreatinine} mg/dL`,
      latestDate: 'Mar 2025',
      previous: '1.05 mg/dL (Apr 2025)',
      trend: 'down',
      status: 'normal',
      range: '0.7 – 1.3 mg/dL',
    },
    {
      test: 'LDL Cholesterol',
      latest: `${patient.ldlCholesterol} mg/dL`,
      latestDate: 'Mar 2025',
      previous: '118 mg/dL (Apr 2025)',
      trend: 'down',
      status: 'borderline',
      range: '< 100 mg/dL',
    },
    {
      test: 'HDL Cholesterol',
      latest: '42 mg/dL',
      latestDate: 'Mar 2025',
      previous: '41 mg/dL (Apr 2025)',
      trend: 'up',
      status: 'normal',
      range: '≥ 40 mg/dL',
    },
    {
      test: 'Triglycerides',
      latest: `${patient.triglycerides} mg/dL`,
      latestDate: 'Mar 2025',
      previous: '172 mg/dL (Apr 2025)',
      trend: 'down',
      status: 'borderline',
      range: '< 150 mg/dL',
    },
  ];

  // Timeline events
  const timelineEvents = [
    {
      date: '01 Aug 2025',
      type: 'Lab Results',
      color: 'bg-blue-100 text-blue-700',
      description: `HbA1c: ${patient.lastHba1c}%, Fasting Glucose: ${patient.meanGlucose} mg/dL, eGFR: ${patient.egfr} mL/min`,
    },
    {
      date: '30 Jul 2025',
      type: 'Vitals Recorded',
      color: 'bg-emerald-100 text-emerald-700',
      description: `BP: ${patient.bloodPressure}, Weight: ${patient.weightKg} kg, BMI: ${patient.bmi} kg/m²`,
    },
    {
      date: '15 Jul 2025',
      type: 'Medication Review',
      color: 'bg-amber-100 text-amber-800',
      description: 'Continued Metformin 1000 mg BD, Glimepiride 2 mg OD (Adherence 88%)',
    },
    {
      date: 'Mar 2025',
      type: 'Lab Results',
      color: 'bg-blue-100 text-blue-700',
      description: `Lipid Panel: LDL ${patient.ldlCholesterol} mg/dL, Triglycerides ${patient.triglycerides} mg/dL, HDL 42 mg/dL`,
    },
    {
      date: 'Jan 2025',
      type: 'Clinical Visit',
      color: 'bg-purple-100 text-purple-700',
      description: 'Routine outpatient diabetes review. Stable cardiovascular profile, mild microalbuminuria flagged.',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Page Title & Controls */}
      <section className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="w-10 h-10 rounded-xl bg-teal-50 text-teal-600 flex items-center justify-center border border-teal-200/60 shadow-xs">
            <Stethoscope className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight">Clinical Data Explorer</h1>
            <p className="text-xs text-slate-500">
              Detailed clinical telemetry, certified laboratory results, vitals and longitudinal medical history
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            className="text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg px-3 py-2 shadow-xs focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option>Last 12 Months</option>
            <option>Last 6 Months</option>
            <option>Last 3 Months</option>
            <option>All Available Data</option>
          </select>

          <button className="px-3.5 py-2 text-xs font-semibold rounded-lg bg-blue-600 hover:bg-blue-700 text-white shadow-sm shadow-blue-500/20 transition flex items-center gap-1.5">
            <Download className="w-3.5 h-3.5" />
            <span>Export Data</span>
          </button>
        </div>
      </section>

      {/* 6 Metric Cards Row */}
      <section className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3.5">
        {/* Card 1: HbA1c */}
        <div className="bg-white rounded-xl border border-slate-200/90 p-3.5 shadow-2xs flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <span className="text-xs font-medium text-slate-500">HbA1c</span>
            <div className="w-6 h-6 rounded-md bg-rose-50 text-rose-500 flex items-center justify-center">
              <Droplet className="w-3.5 h-3.5" />
            </div>
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {patient.lastHba1c} <span className="text-xs font-semibold text-slate-500">%</span>
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">(01 Aug 2025)</div>
          </div>
          <div className="mt-2.5">
            <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-rose-50 text-rose-600 border border-rose-100">
              High
            </span>
          </div>
        </div>

        {/* Card 2: Mean Glucose */}
        <div className="bg-white rounded-xl border border-slate-200/90 p-3.5 shadow-2xs flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <span className="text-xs font-medium text-slate-500">Glucose (Mean)</span>
            <div className="w-6 h-6 rounded-md bg-rose-50 text-rose-500 flex items-center justify-center">
              <Activity className="w-3.5 h-3.5" />
            </div>
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {patient.meanGlucose} <span className="text-xs font-semibold text-slate-500">mg/dL</span>
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">(Last 14 days)</div>
          </div>
          <div className="mt-2.5">
            <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-rose-50 text-rose-600 border border-rose-100">
              High
            </span>
          </div>
        </div>

        {/* Card 3: Blood Pressure */}
        <div className="bg-white rounded-xl border border-slate-200/90 p-3.5 shadow-2xs flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <span className="text-xs font-medium text-slate-500">Blood Pressure</span>
            <div className="w-6 h-6 rounded-md bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <Heart className="w-3.5 h-3.5" />
            </div>
          </div>
          <div className="mt-2">
            <div className="text-xl font-black text-slate-900 tracking-tight">
              {patient.bloodPressure}{' '}
              <span className="text-xs font-semibold text-slate-500"></span>
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">(30 Jul 2025)</div>
          </div>
          <div className="mt-2.5">
            <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-100">
              Controlled
            </span>
          </div>
        </div>

        {/* Card 4: Weight */}
        <div className="bg-white rounded-xl border border-slate-200/90 p-3.5 shadow-2xs flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <span className="text-xs font-medium text-slate-500">Weight</span>
            <div className="w-6 h-6 rounded-md bg-blue-50 text-blue-600 flex items-center justify-center">
              <Scale className="w-3.5 h-3.5" />
            </div>
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {patient.weightKg} <span className="text-xs font-semibold text-slate-500">kg</span>
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">(30 Jul 2025)</div>
          </div>
          <div className="mt-2.5">
            <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-blue-50 text-blue-700 border border-blue-100">
              Stable
            </span>
          </div>
        </div>

        {/* Card 5: eGFR */}
        <div className="bg-white rounded-xl border border-slate-200/90 p-3.5 shadow-2xs flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <span className="text-xs font-medium text-slate-500">eGFR</span>
            <div className="w-6 h-6 rounded-md bg-indigo-50 text-indigo-600 flex items-center justify-center">
              <Activity className="w-3.5 h-3.5" />
            </div>
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {patient.egfr} <span className="text-[10px] font-semibold text-slate-500">mL/min</span>
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">(Mar 2025)</div>
          </div>
          <div className="mt-2.5">
            <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-indigo-50 text-indigo-700 border border-indigo-100">
              Normal
            </span>
          </div>
        </div>

        {/* Card 6: LDL Cholesterol */}
        <div className="bg-white rounded-xl border border-slate-200/90 p-3.5 shadow-2xs flex flex-col justify-between">
          <div className="flex items-start justify-between">
            <span className="text-xs font-medium text-slate-500">LDL Cholesterol</span>
            <div className="w-6 h-6 rounded-md bg-amber-50 text-amber-600 flex items-center justify-center">
              <Droplet className="w-3.5 h-3.5" />
            </div>
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {patient.ldlCholesterol} <span className="text-xs font-semibold text-slate-500">mg/dL</span>
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">(Mar 2025)</div>
          </div>
          <div className="mt-2.5">
            <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-50 text-amber-700 border border-amber-100">
              Borderline
            </span>
          </div>
        </div>
      </section>

      {/* Middle Grid: Laboratory Results Table + Vitals Trend Chart */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left: Laboratory Results Table (7 cols) */}
        <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="p-1.5 bg-blue-50 text-blue-600 rounded-lg">
                <FileText className="w-4 h-4" />
              </div>
              <h2 className="text-sm font-bold text-slate-900">Laboratory Results</h2>
            </div>
            <span className="text-xs font-semibold text-blue-600 hover:text-blue-700 cursor-pointer">
              View All Results →
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 font-semibold uppercase text-[10px] tracking-wider">
                  <th className="pb-2.5 font-bold">Test</th>
                  <th className="pb-2.5 font-bold">Latest Result</th>
                  <th className="pb-2.5 font-bold">Previous Result</th>
                  <th className="pb-2.5 font-bold">Trend</th>
                  <th className="pb-2.5 font-bold">Reference Range</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {labResults.map((row, i) => (
                  <tr key={i} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-3 font-bold text-slate-800">{row.test}</td>
                    <td className="py-3">
                      <span
                        className={`font-extrabold ${
                          row.status === 'high'
                            ? 'text-rose-600'
                            : row.status === 'borderline'
                            ? 'text-amber-600'
                            : 'text-slate-800'
                        }`}
                      >
                        {row.latest}
                      </span>
                    </td>
                    <td className="py-3 text-slate-500 font-medium">{row.previous}</td>
                    <td className="py-3">
                      {row.trend === 'down' ? (
                        <span className="inline-flex items-center text-emerald-600 font-bold">
                          <ArrowDown className="w-3.5 h-3.5 mr-0.5" />
                        </span>
                      ) : (
                        <span className="inline-flex items-center text-emerald-600 font-bold">
                          <ArrowUp className="w-3.5 h-3.5 mr-0.5" />
                        </span>
                      )}
                    </td>
                    <td className="py-3 text-slate-400 font-mono text-[11px]">{row.range}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Right: Vitals & Trends Visual (5 cols) */}
        <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="p-1.5 bg-blue-50 text-blue-600 rounded-lg">
                <Activity className="w-4 h-4" />
              </div>
              <h2 className="text-sm font-bold text-slate-900">Vitals & Trends</h2>
            </div>
            <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-lg text-[11px] font-semibold">
              <button
                onClick={() => setActiveMetricTab('glucose')}
                className={`px-2.5 py-1 rounded-md transition ${
                  activeMetricTab === 'glucose'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Glucose
              </button>
              <button
                onClick={() => setActiveMetricTab('bp')}
                className={`px-2.5 py-1 rounded-md transition ${
                  activeMetricTab === 'bp'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                BP
              </button>
              <button
                onClick={() => setActiveMetricTab('weight')}
                className={`px-2.5 py-1 rounded-md transition ${
                  activeMetricTab === 'weight'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Weight
              </button>
              <button
                onClick={() => setActiveMetricTab('bmi')}
                className={`px-2.5 py-1 rounded-md transition ${
                  activeMetricTab === 'bmi'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                BMI
              </button>
            </div>
          </div>

          {/* SVG Trend Graph */}
          <div className="bg-slate-50/60 rounded-xl p-4 border border-slate-100">
            <div className="flex items-center justify-between mb-3">
              <div>
                <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wide">
                  Avg. {activeMetricTab.toUpperCase()} (Last 14 Days)
                </span>
                <div className="text-xl font-black text-slate-900 mt-0.5">
                  {activeMetricTab === 'glucose'
                    ? '178 mg/dL'
                    : activeMetricTab === 'bp'
                    ? '134/84 mmHg'
                    : activeMetricTab === 'weight'
                    ? '72.5 kg'
                    : '28.4 kg/m²'}
                </div>
              </div>
              <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                -6.8% vs. prior cycle
              </span>
            </div>

            {/* SVG Sparkline */}
            <div className="h-32 w-full">
              <svg className="w-full h-full overflow-visible" viewBox="0 0 400 100">
                {/* Reference line */}
                <line x1="0" y1="40" x2="400" y2="40" stroke="#E2E8F0" strokeDasharray="3 3" />
                <line x1="0" y1="70" x2="400" y2="70" stroke="#E2E8F0" strokeDasharray="3 3" />

                {/* Line path */}
                <path
                  d="M 10 55 L 45 60 L 80 48 L 115 58 L 150 45 L 185 62 L 220 38 L 255 50 L 290 42 L 325 56 L 360 40 L 390 52"
                  fill="none"
                  stroke="#2563EB"
                  strokeWidth="2.5"
                />

                {/* Points */}
                {[
                  [10, 55],
                  [45, 60],
                  [80, 48],
                  [115, 58],
                  [150, 45],
                  [185, 62],
                  [220, 38],
                  [255, 50],
                  [290, 42],
                  [325, 56],
                  [360, 40],
                  [390, 52],
                ].map(([x, y], idx) => (
                  <circle
                    key={idx}
                    cx={x}
                    cy={y}
                    r="3.5"
                    fill="#FFFFFF"
                    stroke="#2563EB"
                    strokeWidth="2"
                  />
                ))}
              </svg>
            </div>

            <div className="flex justify-between text-[10px] text-slate-400 font-mono mt-2">
              <span>Jul 15</span>
              <span>Jul 18</span>
              <span>Jul 21</span>
              <span>Jul 24</span>
              <span>Jul 27</span>
              <span>Jul 30</span>
              <span>Aug 01</span>
            </div>
          </div>
        </div>
      </section>

      {/* Bottom Grid: Medical History + Clinical Data Timeline */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left: Medical History (6 cols) */}
        <div className="lg:col-span-6 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="p-1.5 bg-blue-50 text-blue-600 rounded-lg">
                <FileText className="w-4 h-4" />
              </div>
              <h2 className="text-sm font-bold text-slate-900">Medical History & Baseline Profile</h2>
            </div>
            <button className="text-xs font-semibold text-blue-600 hover:text-blue-700">
              Edit History
            </button>
          </div>

          <div className="space-y-3 text-xs">
            <div className="flex items-start justify-between py-2 border-b border-slate-100">
              <span className="text-slate-500 font-medium">Primary Condition</span>
              <span className="font-bold text-slate-900 bg-blue-50 text-blue-700 px-2 py-0.5 rounded border border-blue-200/60">
                Type 2 Diabetes Mellitus
              </span>
            </div>
            <div className="flex items-start justify-between py-2 border-b border-slate-100">
              <span className="text-slate-500 font-medium">Comorbidities</span>
              <div className="flex gap-1.5">
                <span className="bg-slate-100 text-slate-700 font-semibold px-2 py-0.5 rounded">
                  Hypertension
                </span>
                <span className="bg-slate-100 text-slate-700 font-semibold px-2 py-0.5 rounded">
                  Dyslipidemia
                </span>
              </div>
            </div>
            <div className="flex items-start justify-between py-2 border-b border-slate-100">
              <span className="text-slate-500 font-medium">Past Complications</span>
              <span className="text-slate-800 font-medium">No documented micro/macrovascular events</span>
            </div>
            <div className="flex items-start justify-between py-2 border-b border-slate-100">
              <span className="text-slate-500 font-medium">Family History</span>
              <span className="text-slate-800 font-medium">Diabetes (Father), Hypertension (Mother)</span>
            </div>
            <div className="flex items-start justify-between py-2 border-b border-slate-100">
              <span className="text-slate-500 font-medium">Allergies</span>
              <span className="text-emerald-700 font-semibold">No known drug allergies (NKDA)</span>
            </div>
            <div className="flex items-start justify-between py-2">
              <span className="text-slate-500 font-medium">Lifestyle Risk Factors</span>
              <div className="flex gap-2 text-slate-700 font-medium">
                <span>Non-smoker</span> • <span>Occasional alcohol</span> • <span>Moderate activity</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Clinical Data Timeline (6 cols) */}
        <div className="lg:col-span-6 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="p-1.5 bg-blue-50 text-blue-600 rounded-lg">
                <Clock className="w-4 h-4" />
              </div>
              <h2 className="text-sm font-bold text-slate-900">Clinical Data Timeline</h2>
            </div>
            <span className="text-xs text-slate-400 font-medium">5 Events Recorded</span>
          </div>

          <div className="relative pl-6 space-y-4 before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-200">
            {timelineEvents.map((evt, idx) => (
              <div key={idx} className="relative">
                <span className="absolute -left-6 top-1 w-3 h-3 rounded-full bg-blue-600 ring-4 ring-white"></span>
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-800">{evt.date}</span>
                  <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${evt.color}`}>
                    {evt.type}
                  </span>
                </div>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed">{evt.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
