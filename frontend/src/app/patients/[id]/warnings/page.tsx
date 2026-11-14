'use client';

import React, { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle2, Clock, Filter, ShieldCheck } from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';

export default function EarlyWarningsPage({ params }: { params: { id: string } }) {
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);
  const [activeTab, setActiveTab] = useState<'active' | 'history' | 'resolved'>('active');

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
            <AlertTriangle className="w-5 h-5 text-rose-600" />
            Early Warning Alerts &amp; Deterioration Signals
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Real-time pattern detection indicating short-term glycemic decompensation or therapy failure
          </p>
        </div>

        <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl text-xs font-semibold">
          <button
            onClick={() => setActiveTab('active')}
            className={`px-3 py-1.5 rounded-lg transition ${
              activeTab === 'active' ? 'bg-rose-600 text-white font-bold shadow-xs' : 'text-slate-600'
            }`}
          >
            Active (3)
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`px-3 py-1.5 rounded-lg transition ${
              activeTab === 'history' ? 'bg-blue-600 text-white font-bold shadow-xs' : 'text-slate-600'
            }`}
          >
            History (6)
          </button>
          <button
            onClick={() => setActiveTab('resolved')}
            className={`px-3 py-1.5 rounded-lg transition ${
              activeTab === 'resolved' ? 'bg-emerald-600 text-white font-bold shadow-xs' : 'text-slate-600'
            }`}
          >
            Resolved (8)
          </button>
        </div>
      </div>

      {/* Warnings List */}
      <div className="space-y-3.5">
        {patient.earlyWarnings.map((w) => (
          <div
            key={w.id}
            className={`p-5 rounded-2xl border shadow-xs bg-white flex flex-col md:flex-row items-start md:items-center justify-between gap-4 ${
              w.severity === 'High' ? 'border-rose-200' : 'border-amber-200'
            }`}
          >
            <div className="flex items-start gap-3.5">
              <div
                className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${
                  w.severity === 'High' ? 'bg-rose-50 text-rose-600' : 'bg-amber-50 text-amber-600'
                }`}
              >
                <AlertTriangle className="w-5 h-5" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="text-sm font-bold text-slate-900">{w.title}</h3>
                  <span
                    className={`text-[10px] font-bold px-2 py-0.2 rounded-full border ${
                      w.severity === 'High'
                        ? 'bg-rose-50 text-rose-700 border-rose-200'
                        : 'bg-amber-50 text-amber-700 border-amber-200'
                    }`}
                  >
                    {w.severity} Severity
                  </span>
                  <span className="text-[10px] text-slate-400 font-mono">{w.date}</span>
                </div>
                <p className="text-xs text-slate-600 mt-1">{w.description}</p>
                <div className="mt-2 text-[11px] font-semibold text-slate-700 flex items-center gap-1.5">
                  <span className="text-blue-600">Action Recommended:</span>
                  <span>{w.actionRequired}</span>
                </div>
              </div>
            </div>

            <div className="flex items-center gap-2 shrink-0 w-full md:w-auto justify-end">
              <button
                type="button"
                className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold rounded-xl transition"
              >
                Acknowledge
              </button>
              <button
                type="button"
                className="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-xl shadow-xs transition"
              >
                Order Clinical Review
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
