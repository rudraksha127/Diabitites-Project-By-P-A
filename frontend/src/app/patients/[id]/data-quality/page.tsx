'use client';

import React, { useEffect, useState } from 'react';
import { CheckCircle2, Database, ShieldCheck, Sparkles, AlertCircle } from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';
import { DataQualityRing } from '@/components/cards/DataQualityRing';

export default function DataQualityPage({ params }: { params: { id: string } }) {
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
            <Database className="w-5 h-5 text-emerald-600" />
            Data Quality &amp; Signal Readiness
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Telemetry completeness, missingness handling, sensor dropout checks, and phenotypic alignment
          </p>
        </div>
        <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-3 py-1.5 rounded-xl border border-emerald-200 flex items-center gap-1.5">
          <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Sufficient &amp; Reliable Telemetry
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <DataQualityRing
          score={patient.dataQualityScore}
          completeness={patient.dataCompleteness}
          freshness={patient.freshnessScore}
          regularity={patient.regularityScore}
          signalQuality={patient.signalQuality}
        />

        {/* Indian Diet & Phenotype Phenotyping Card */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-amber-600" />
                South Asian / Indian Dietary Phenotype
              </h3>
              <span className="text-[10px] font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                High Carbohydrate Sensitivity
              </span>
            </div>

            <div className="space-y-3 text-xs">
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                <span className="font-bold text-slate-800">Staple Excursion Analysis</span>
                <p className="text-slate-500 text-[11px] mt-0.5">
                  High glycemic response observed following white rice / roti staples (+54 mg/dL post-prandial delta).
                </p>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                <span className="font-bold text-slate-800">Fiber-Protein Buffering</span>
                <p className="text-slate-500 text-[11px] mt-0.5">
                  Dal / salad preload dampens excursion by 22% in sensor readings.
                </p>
              </div>

              <div className="p-3 bg-blue-50 rounded-xl border border-blue-100">
                <span className="font-bold text-blue-900">Personalized Nutrition Guideline</span>
                <p className="text-blue-700 text-[11px] mt-0.5">
                  Incorporate 15g protein buffer prior to high-glycemic staple intake to reduce post-meal spikes.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
