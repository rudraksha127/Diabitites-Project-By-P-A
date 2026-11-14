'use client';

import React, { useEffect, useState } from 'react';
import { Heart, Activity, AlertTriangle, ShieldCheck, TrendingUp, Droplet } from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';

export default function ComplicationRiskPage({ params }: { params: { id: string } }) {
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
            <Heart className="w-5 h-5 text-rose-600" />
            Complication Risk Assessment &amp; Prognosis
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Estimated 1–5 year progression risks for cardiovascular, renal (nephropathy), and microvascular complications
          </p>
        </div>
        <span className="text-xs font-bold text-amber-700 bg-amber-50 px-3 py-1.5 rounded-xl border border-amber-200">
          Prognostic Horizon: 12 Months
        </span>
      </div>

      {/* 3 Organ Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {patient.organComplications.map((c) => (
          <div key={c.organ} className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-bold text-slate-500 uppercase">{c.organ}</span>
                <span
                  className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                    c.level === 'High'
                      ? 'bg-rose-50 text-rose-700 border-rose-200'
                      : c.level === 'Moderate'
                      ? 'bg-amber-50 text-amber-700 border-amber-200'
                      : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                  }`}
                >
                  {c.level} Risk
                </span>
              </div>
              <div className="my-2">
                <span className="text-3xl font-extrabold text-slate-900">{c.riskPercent}%</span>
              </div>
              <p className="text-xs text-slate-600 font-medium">{c.trajectory}</p>
              <div className="mt-3 p-2.5 bg-slate-50 rounded-xl text-[11px] text-slate-500 font-mono">
                {c.biomarker}
              </div>
            </div>

            <div className="mt-4 pt-3 border-t border-slate-100 text-xs text-slate-600">
              <span className="font-bold text-blue-700">Guideline: </span>
              {c.actionGuideline}
            </div>
          </div>
        ))}
      </div>

      {/* 12-Month Multi-Organ Risk Progression Chart */}
      <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
        <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-blue-600" />
          12-Month Progression Projections
        </h3>

        <div className="h-44 w-full">
          <svg viewBox="0 0 500 160" className="w-full h-full" preserveAspectRatio="none">
            {/* Grid */}
            <line x1="40" y1="20" x2="480" y2="20" stroke="#f1f5f9" strokeDasharray="3 3" />
            <line x1="40" y1="60" x2="480" y2="60" stroke="#f1f5f9" strokeDasharray="3 3" />
            <line x1="40" y1="100" x2="480" y2="100" stroke="#f1f5f9" strokeDasharray="3 3" />
            <line x1="40" y1="140" x2="480" y2="140" stroke="#e2e8f0" />

            <text x="10" y="24" fontSize="10" fill="#94a3b8">30%</text>
            <text x="10" y="64" fontSize="10" fill="#94a3b8">20%</text>
            <text x="10" y="104" fontSize="10" fill="#94a3b8">10%</text>
            <text x="10" y="144" fontSize="10" fill="#94a3b8">0%</text>

            {/* Kidney (Amber) */}
            <polyline fill="none" stroke="#f59e0b" strokeWidth="2" points="50,90 120,86 190,82 260,80 330,76 400,72 470,68" />
            {/* Cardio (Rose) */}
            <polyline fill="none" stroke="#f43f5e" strokeWidth="2" points="50,110 120,108 190,105 260,102 330,98 400,94 470,90" />
            {/* Retino (Emerald) */}
            <polyline fill="none" stroke="#10b981" strokeWidth="2" points="50,128 120,126 190,125 260,125 330,124 400,124 470,122" />

            <text x="50" y="154" fontSize="9" fill="#94a3b8">Sep</text>
            <text x="120" y="154" fontSize="9" fill="#94a3b8">Nov</text>
            <text x="190" y="154" fontSize="9" fill="#94a3b8">Jan</text>
            <text x="260" y="154" fontSize="9" fill="#94a3b8">Mar</text>
            <text x="330" y="154" fontSize="9" fill="#94a3b8">May</text>
            <text x="400" y="154" fontSize="9" fill="#94a3b8">Jul</text>
            <text x="470" y="154" fontSize="9" fill="#94a3b8">Aug</text>
          </svg>
        </div>
      </div>
    </div>
  );
}
