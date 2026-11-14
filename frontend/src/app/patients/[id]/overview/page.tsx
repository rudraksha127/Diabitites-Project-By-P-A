'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  Brain,
  Check,
  CheckCircle2,
  Clock,
  Copy,
  Database,
  Droplet,
  FileText,
  Heart,
  LineChart,
  Pill,
  Printer,
  ShieldCheck,
  TrendingUp,
} from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';
import { RiskGauge } from '@/components/cards/RiskGauge';
import { DataQualityRing } from '@/components/cards/DataQualityRing';
import { GlucoseTrendChart } from '@/components/charts/GlucoseTrendChart';
import { Hba1cTrendChart } from '@/components/charts/Hba1cTrendChart';
import { useToast } from '@/components/ui/Toast';

export default function PatientOverviewPage({ params }: { params: { id: string } }) {
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);
  const [copied, setCopied] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    fetchPatientDetail(params.id).then(setPatient);
  }, [params.id]);

  const handleCopySummary = () => {
    if (!patient) return;
    const summary = `DIARISK AI CLINICAL SUMMARY
Patient: ${patient.name} (${patient.id}) | UHID: ${patient.uhid}
Age/Sex: ${patient.age}Y/${patient.gender} | Diagnosis: ${patient.diabetesType} (${patient.durationYears}y duration)
HbA1c: ${patient.lastHba1c}% | Mean Glucose: ${patient.meanGlucose} mg/dL | CV: ${patient.glucoseCvPercent}%
BP: ${patient.bloodPressure} | BMI: ${patient.bmi} kg/m² | eGFR: ${patient.egfr} mL/min
Deterioration Risk (14-Day): ${patient.riskPercent}% (${patient.riskCategory})
Active Regimen: ${patient.medications.map((m) => `${m.name} ${m.dose}`).join(', ')}
Clinical Priority: Mitigate 14-day glycemic escalation; assess SGLT2i add-on.`;

    navigator.clipboard.writeText(summary);
    setCopied(true);
    toast({
      type: 'success',
      title: 'EHR Summary Copied',
      message: 'Structured clinical record copied to clipboard.',
    });
    setTimeout(() => setCopied(false), 2000);
  };

  const handlePrint = () => {
    window.print();
  };

  if (!patient) {
    return (
      <div className="bg-white p-12 rounded-2xl border border-slate-200 text-center animate-pulse">
        <p className="text-sm font-semibold text-slate-500">
          Loading patient telemetry and predictive indicators...
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Top Clinical Action Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 no-print">
        <div>
          <h2 className="text-base font-bold text-slate-900 tracking-tight">
            Patient Health &amp; Prognostic Intelligence Summary
          </h2>
          <p className="text-xs text-slate-500">
            Real-time longitudinal evaluation synthesized from 400k+ research sensor and encounter datapoints.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleCopySummary}
            className="px-3 py-1.5 text-xs font-semibold rounded-xl bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 shadow-2xs transition flex items-center gap-1.5"
            title="Copy formatted clinical summary for EHR paste"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5 text-slate-500" />}
            <span>{copied ? 'Copied' : 'Copy Summary'}</span>
          </button>

          <button
            onClick={handlePrint}
            className="px-3 py-1.5 text-xs font-semibold rounded-xl bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 shadow-2xs transition flex items-center gap-1.5"
          >
            <Printer className="w-3.5 h-3.5 text-slate-500" />
            <span>Print Dossier</span>
          </button>

          <Link
            href={`/patients/${patient.id}/orders`}
            className="px-3.5 py-1.5 text-xs font-semibold rounded-xl bg-blue-600 hover:bg-blue-700 text-white shadow-sm shadow-blue-500/20 transition flex items-center gap-1.5"
          >
            <Pill className="w-3.5 h-3.5" />
            <span>Review &amp; Prescribe</span>
          </Link>
        </div>
      </div>

      {/* Row 1: Overall Risk, Key Health Metrics, Data Trust & Readiness */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* 1. Overall Risk (Next 14 Days) */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-bold text-slate-900">Overall Deterioration Risk</h3>
            <span className="text-[10px] font-bold text-rose-700 bg-rose-50 px-2 py-0.5 rounded-full border border-rose-200">
              Next 14 Days
            </span>
          </div>
          <RiskGauge
            score={patient.riskPercent}
            category={patient.riskCategory}
            horizonDays={patient.predictionHorizonDays}
            confidence={patient.confidenceScore}
          />
          <div className="mt-2 text-center text-xs text-rose-800 font-semibold bg-rose-50/70 p-2.5 rounded-xl border border-rose-200/60 leading-snug">
            Short-term deterioration probability at <strong>{patient.riskPercent}%</strong> (+{patient.riskDeltaPercent}% vs. prior cycle). Clinical review advised.
          </div>
        </div>

        {/* 2. Key Health Metrics (Latest) */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-bold text-slate-900">Key Health Telemetry</h3>
            <span className="text-[10px] font-semibold text-slate-400 font-mono">Calibrated</span>
          </div>

          <div className="grid grid-cols-3 gap-3 my-auto">
            <div className="p-3 bg-red-50/50 rounded-xl border border-red-100 flex flex-col justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider text-red-600">HbA1c</span>
              <div className="my-1">
                <span className="text-2xl font-black text-red-700 tabular-nums">{patient.lastHba1c}%</span>
              </div>
              <span className="text-[10px] font-bold text-red-600">+0.6% vs last</span>
            </div>

            <div className="p-3 bg-red-50/50 rounded-xl border border-red-100 flex flex-col justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider text-red-600">Glucose (Mean)</span>
              <div className="my-1">
                <span className="text-2xl font-black text-red-700 tabular-nums">{patient.meanGlucose}</span>
                <span className="text-[10px] text-red-600 font-semibold ml-0.5">mg/dL</span>
              </div>
              <span className="text-[10px] font-bold text-red-600">+18 mg/dL</span>
            </div>

            <div className="p-3 bg-amber-50/50 rounded-xl border border-amber-100 flex flex-col justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider text-amber-700">Variability (CV)</span>
              <div className="my-1">
                <span className="text-2xl font-black text-amber-800 tabular-nums">{patient.glucoseCvPercent}%</span>
              </div>
              <span className="text-[10px] font-bold text-amber-700 bg-amber-100 px-1.5 py-0.2 rounded w-fit">
                High
              </span>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-100 grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-slate-400">Blood Pressure:</span>{' '}
              <strong className="text-slate-800 font-mono tabular-nums">{patient.bloodPressure}</strong>
            </div>
            <div>
              <span className="text-slate-400">Time-In-Range:</span>{' '}
              <strong className="text-slate-800 font-mono tabular-nums">{patient.timeInRangePercent}%</strong>
            </div>
          </div>
        </div>

        {/* 3. Data Trust & Readiness */}
        <DataQualityRing
          score={patient.dataQualityScore}
          completeness={patient.dataCompleteness}
          freshness={patient.freshnessScore}
          regularity={patient.regularityScore}
          signalQuality={patient.signalQuality}
        />
      </div>

      {/* Row 2: Longitudinal Glycemic & HbA1c Trajectories */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <LineChart className="w-4 h-4 text-blue-600" />
              Glucose Trend (Last 30 Days)
            </h3>
            <span className="text-[10px] font-semibold text-slate-400 font-mono">15-min CGM Telemetry</span>
          </div>
          <GlucoseTrendChart points={patient.glucoseTrend30Days} />
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-emerald-600" />
              HbA1c Trend (Last 2 Years)
            </h3>
            <span className="text-[10px] font-semibold text-slate-400 font-mono">NGSP Certified Labs</span>
          </div>
          <Hba1cTrendChart points={patient.hba1cTrend2Years} />
        </div>
      </div>

      {/* Row 3: Medication & Response + Pattern Intelligence + Early Warnings */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Medication & Response Summary */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <Pill className="w-4 h-4 text-blue-600" />
                Medication &amp; Response
              </h3>
              <Link href={`/patients/${patient.id}/medications`} className="text-[11px] font-bold text-blue-600 hover:underline">
                View All →
              </Link>
            </div>
            <div className="space-y-2 text-xs">
              {patient.medications.map((m) => (
                <div key={m.id} className="p-2.5 bg-slate-50 rounded-xl border border-slate-100 flex items-center justify-between">
                  <div>
                    <span className="font-bold text-slate-900">{m.name}</span>
                    <p className="text-[10px] text-slate-500 mt-0.5">{m.dose} · {m.evidenceTier}</p>
                  </div>
                  <span className="text-[10px] font-bold text-blue-700 bg-blue-100/60 px-2 py-0.5 rounded-full tabular-nums">
                    {m.adherencePercent}% Adherence
                  </span>
                </div>
              ))}
            </div>
          </div>
          <div className="mt-3 text-[11px] text-slate-500 border-t border-slate-100 pt-2 flex items-center justify-between">
            <span>Observed Response:</span>
            <strong className="text-emerald-700 font-bold">Suboptimal (+18% mean glucose post titration)</strong>
          </div>
        </div>

        {/* Patient Pattern Intelligence Alert (Purple Box) */}
        <div className="bg-gradient-to-br from-purple-50/80 to-indigo-50/50 rounded-2xl border border-purple-200/80 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 text-purple-900 font-bold text-xs uppercase tracking-wider mb-2">
              <Brain className="w-4 h-4 text-purple-600" />
              <span>Pattern Intelligence</span>
            </div>
            <h4 className="text-sm font-extrabold text-slate-900">Personal Baseline Divergence (Delta +25%)</h4>
            <p className="text-xs text-slate-600 mt-2 leading-relaxed">
              Glucose coefficient of variation has escalated significantly above personal baseline (<strong className="text-purple-900">+25% increase</strong>), signaling immediate risk of short-term glycemic deterioration.
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-purple-200/60 flex items-center gap-2 flex-wrap text-[11px] font-bold">
            <span className="px-2 py-0.5 bg-rose-100 text-rose-800 rounded-md">↑ Variability High</span>
            <span className="px-2 py-0.5 bg-amber-100 text-amber-800 rounded-md">↑ Glucose Rising</span>
            <span className="px-2 py-0.5 bg-blue-100 text-blue-800 rounded-md">Response Moderate</span>
          </div>
        </div>

        {/* Early Warnings Mini Feed */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-rose-600" />
                Early Warnings (Recent)
              </h3>
              <Link href={`/patients/${patient.id}/warnings`} className="text-[11px] font-bold text-rose-600 hover:underline">
                View All →
              </Link>
            </div>
            <div className="space-y-2 text-xs">
              {patient.earlyWarnings.map((w) => (
                <div key={w.id} className="p-2.5 bg-rose-50/50 rounded-xl border border-rose-100 flex items-start gap-2.5">
                  <AlertTriangle className="w-4 h-4 text-rose-600 mt-0.5 shrink-0" />
                  <div>
                    <span className="font-bold text-slate-900">{w.title}</span>
                    <p className="text-[11px] text-slate-600 mt-0.5 leading-snug">{w.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Row 4: Complications, Care Progress & Next Review */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <Heart className="w-4 h-4 text-rose-600" />
              Complication Risk (Estimated)
            </h3>
            <Link href={`/patients/${patient.id}/complications`} className="text-[11px] font-bold text-blue-600 hover:underline">
              Details →
            </Link>
          </div>
          <div className="grid grid-cols-3 gap-2 text-center text-xs">
            <div className="p-2.5 bg-slate-50 rounded-xl border border-slate-100">
              <span className="text-[10px] text-slate-500 font-medium">Cardiovascular</span>
              <p className="text-base font-bold text-amber-600 mt-0.5 tabular-nums">12%</p>
              <span className="text-[9px] text-amber-700 bg-amber-100 px-1.5 py-0.2 rounded-full font-bold">Moderate</span>
            </div>
            <div className="p-2.5 bg-slate-50 rounded-xl border border-slate-100">
              <span className="text-[10px] text-slate-500 font-medium">Kidney Risk</span>
              <p className="text-base font-bold text-amber-600 mt-0.5 tabular-nums">18%</p>
              <span className="text-[9px] text-amber-700 bg-amber-100 px-1.5 py-0.2 rounded-full font-bold">Moderate</span>
            </div>
            <div className="p-2.5 bg-slate-50 rounded-xl border border-slate-100">
              <span className="text-[10px] text-slate-500 font-medium">Retinopathy</span>
              <p className="text-base font-bold text-emerald-600 mt-0.5 tabular-nums">8%</p>
              <span className="text-[9px] text-emerald-700 bg-emerald-100 px-1.5 py-0.2 rounded-full font-bold">Low</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-900">Health Progress &amp; Care Gaps</h3>
            <div className="mt-2 space-y-1.5 text-xs text-slate-600">
              <p className="flex items-center gap-1.5"><CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> Recent CGM records available</p>
              <p className="flex items-center gap-1.5"><CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> Kidney profile trend available</p>
              <p className="flex items-center gap-1.5 text-amber-700 font-medium"><Clock className="w-3.5 h-3.5 text-amber-600" /> Next HbA1c test due in 2 weeks</p>
            </div>
          </div>
          <div className="w-16 h-16 rounded-full bg-emerald-50 border-4 border-emerald-500 flex flex-col items-center justify-center shrink-0">
            <span className="text-sm font-bold text-emerald-700 tabular-nums">3/5</span>
            <span className="text-[8px] font-bold text-emerald-600 uppercase">Done</span>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-bold text-slate-900">Next Clinical Review</h3>
              <Link href={`/patients/${patient.id}/care-plan`} className="text-[11px] font-bold text-blue-600 hover:underline">
                View Plan →
              </Link>
            </div>
            <div className="space-y-1.5 text-xs text-slate-700">
              <div className="flex items-center gap-2">
                <span className="w-5 h-5 rounded-md bg-blue-100 text-blue-800 font-bold flex items-center justify-center text-[10px]">01</span>
                <span>Recent glucose variability &amp; nocturnal surge</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-5 h-5 rounded-md bg-blue-100 text-blue-800 font-bold flex items-center justify-center text-[10px]">02</span>
                <span>Medication response &amp; titration verification</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-5 h-5 rounded-md bg-blue-100 text-blue-800 font-bold flex items-center justify-center text-[10px]">03</span>
                <span>Upcoming repeat HbA1c lab assessment</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
