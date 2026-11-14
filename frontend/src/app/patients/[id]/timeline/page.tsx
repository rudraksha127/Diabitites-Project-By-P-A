'use client';

import React, { useEffect, useState } from 'react';
import { Clock, Filter, LineChart, TrendingUp, Calendar, Droplet, Pill, Stethoscope } from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';
import { GlucoseTrendChart } from '@/components/charts/GlucoseTrendChart';
import { Hba1cTrendChart } from '@/components/charts/Hba1cTrendChart';

export default function HealthTimelinePage({ params }: { params: { id: string } }) {
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);
  const [timeWindow, setTimeWindow] = useState<'6M' | '12M' | '24M' | 'All'>('12M');

  useEffect(() => {
    fetchPatientDetail(params.id).then(setPatient);
  }, [params.id]);

  if (!patient) return null;

  return (
    <div className="space-y-6">
      {/* Top Banner with Time Window Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs">
        <div>
          <h2 className="text-lg font-extrabold text-slate-900 flex items-center gap-2">
            <Clock className="w-5 h-5 text-blue-600" />
            Longitudinal Health Timeline
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Continuous glucose telemetry, HbA1c trajectory, and medication titration events
          </p>
        </div>

        <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl text-xs font-semibold">
          {(['6M', '12M', '24M', 'All'] as const).map((w) => (
            <button
              key={w}
              onClick={() => setTimeWindow(w)}
              className={`px-3 py-1.5 rounded-lg transition ${
                timeWindow === w
                  ? 'bg-blue-600 text-white font-bold shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {w}
            </button>
          ))}
        </div>
      </div>

      {/* Dual Trajectories */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs">
          <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
            <Droplet className="w-4 h-4 text-blue-600" />
            Glucose Trend (15-min CGM Telemetry)
          </h3>
          <GlucoseTrendChart points={patient.glucoseTrend30Days} />
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs">
          <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-emerald-600" />
            Longitudinal Glycosylated Hemoglobin (HbA1c)
          </h3>
          <Hba1cTrendChart points={patient.hba1cTrend2Years} />
        </div>
      </div>

      {/* Timeline of Clinical Events */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs">
        <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
          <Calendar className="w-4 h-4 text-purple-600" />
          Clinical &amp; Telemetry Event Ledger
        </h3>

        <div className="relative pl-6 space-y-5 before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-200">
          <div className="relative">
            <div className="absolute -left-[23px] top-1.5 w-2.5 h-2.5 rounded-full bg-blue-600 ring-4 ring-blue-100"></div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                <Droplet className="w-3.5 h-3.5 text-blue-600" /> Laboratory Venipuncture
              </span>
              <span className="text-[10px] text-slate-400 font-mono">01 Aug 2025</span>
            </div>
            <p className="text-xs text-slate-600 mt-1">HbA1c: 8.2% · Fasting Glucose: 168 mg/dL · eGFR: 88 mL/min/1.73m²</p>
          </div>

          <div className="relative">
            <div className="absolute -left-[23px] top-1.5 w-2.5 h-2.5 rounded-full bg-amber-500 ring-4 ring-amber-100"></div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                <Pill className="w-3.5 h-3.5 text-amber-600" /> Medication Titration
              </span>
              <span className="text-[10px] text-slate-400 font-mono">15 Mar 2025</span>
            </div>
            <p className="text-xs text-slate-600 mt-1">Metformin titrated from 500 mg BD to 1000 mg BD; Glimepiride continued at 2 mg OD.</p>
          </div>

          <div className="relative">
            <div className="absolute -left-[23px] top-1.5 w-2.5 h-2.5 rounded-full bg-emerald-500 ring-4 ring-emerald-100"></div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                <Stethoscope className="w-3.5 h-3.5 text-emerald-600" /> In-Clinic Diabetologist Consultation
              </span>
              <span className="text-[10px] text-slate-400 font-mono">10 Jan 2025</span>
            </div>
            <p className="text-xs text-slate-600 mt-1">Routine comprehensive review. Fundus screening normal; foot monofilament exam intact.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
