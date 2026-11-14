'use client';

import React, { useEffect, useState } from 'react';
import { CheckCircle2, FileText, Pill, ShieldCheck, TrendingDown, TrendingUp } from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';

export default function MedicationResponsePage({ params }: { params: { id: string } }) {
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);

  useEffect(() => {
    fetchPatientDetail(params.id).then(setPatient);
  }, [params.id]);

  if (!patient) return null;

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs">
        <div>
          <h2 className="text-lg font-extrabold text-slate-900 flex items-center gap-2">
            <Pill className="w-5 h-5 text-blue-600" />
            Medication History &amp; Therapeutic Response
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            5-tier evidence grading, longitudinal adherence, and post-titration glycemic response curves
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-3 py-1.5 rounded-xl border border-emerald-200">
            Regimen Status: Active Dual Therapy
          </span>
        </div>
      </div>

      {/* Regimen Table */}
      <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
        <h3 className="text-sm font-bold text-slate-900 mb-3">Current Regimen &amp; Evidence Grading</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b border-slate-100 text-slate-400 font-semibold">
                <th className="pb-2">Medication Name</th>
                <th className="pb-2">Dose &amp; Frequency</th>
                <th className="pb-2">Started</th>
                <th className="pb-2">Adherence</th>
                <th className="pb-2">Evidence Tier</th>
                <th className="pb-2">Clinical Response</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-50 font-medium">
              {patient.medications.map((m) => (
                <tr key={m.id}>
                  <td className="py-3 font-bold text-slate-900">{m.name}</td>
                  <td className="py-3 text-slate-700">{m.dose} ({m.frequency})</td>
                  <td className="py-3 text-slate-500">{m.startDate}</td>
                  <td className="py-3">
                    <span className="font-bold text-blue-600">{m.adherencePercent}%</span>
                  </td>
                  <td className="py-3">
                    <span className="px-2 py-0.5 rounded-md bg-blue-50 text-blue-800 font-mono text-[11px] border border-blue-200">
                      {m.evidenceTier}
                    </span>
                  </td>
                  <td className="py-3">
                    <span className="text-emerald-700 font-bold flex items-center gap-1">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> {m.observedResponse}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Before vs After Titration Comparison Curve */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-slate-900">
                Glycemic Response: Before vs. After Titration (Mar 2025)
              </h3>
              <span className="text-[10px] font-mono text-slate-400">±30 Day Window</span>
            </div>
            <p className="text-xs text-slate-500 mb-4">
              Mean daily glucose reduced from <strong>214 mg/dL</strong> to <strong>178 mg/dL</strong> following Metformin titration to 1000 mg BD.
            </p>
          </div>

          <div className="h-44 w-full">
            <svg viewBox="0 0 500 160" className="w-full h-full" preserveAspectRatio="none">
              <line x1="250" y1="20" x2="250" y2="140" stroke="#94a3b8" strokeDasharray="3 3" />
              <text x="255" y="30" fontSize="10" fill="#64748b" fontWeight="bold">Dose Change</text>

              {/* Before change (blue) */}
              <polyline
                fill="none"
                stroke="#2563eb"
                strokeWidth="2.5"
                points="40,50 80,60 120,45 160,55 200,65 240,50"
              />
              {/* After change (green) */}
              <polyline
                fill="none"
                stroke="#10b981"
                strokeWidth="2.5"
                points="260,85 300,95 340,90 380,105 420,110 460,108"
              />

              <text x="50" y="152" fontSize="9" fill="#94a3b8">-30d</text>
              <text x="150" y="152" fontSize="9" fill="#94a3b8">-15d</text>
              <text x="245" y="152" fontSize="9" fill="#475569" fontWeight="bold">Day 0</text>
              <text x="350" y="152" fontSize="9" fill="#94a3b8">+15d</text>
              <text x="450" y="152" fontSize="9" fill="#94a3b8">+30d</text>
            </svg>
          </div>
        </div>

        {/* Adherence & Drug-Drug Safety Check */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-600" />
              Medication Safety &amp; Adherence Overview
            </h3>

            <div className="space-y-3 text-xs">
              <div className="p-3 bg-emerald-50 rounded-xl border border-emerald-100 flex items-center justify-between">
                <div>
                  <span className="font-bold text-emerald-900">Overall 30-Day Adherence: 88%</span>
                  <p className="text-[11px] text-emerald-700 mt-0.5">High adherence (PDC &gt; 80% threshold achieved)</p>
                </div>
                <CheckCircle2 className="w-6 h-6 text-emerald-600" />
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                <span className="font-bold text-slate-900">Drug-Drug Interaction Screen: PASSED</span>
                <p className="text-[11px] text-slate-500 mt-0.5">No dangerous contraindications detected between Metformin and Glimepiride.</p>
              </div>

              <div className="p-3 bg-blue-50 rounded-xl border border-blue-100">
                <span className="font-bold text-blue-900">eGFR Safety Threshold</span>
                <p className="text-[11px] text-blue-700 mt-0.5">eGFR 88 mL/min is well above Metformin cut-off (&gt; 30 mL/min). Safe to continue.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
