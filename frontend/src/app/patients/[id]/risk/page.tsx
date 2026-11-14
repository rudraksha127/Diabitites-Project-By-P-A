'use client';

import React, { useEffect, useState } from 'react';
import { AlertTriangle, Brain, BrainCircuit, CheckCircle2, FileText, LineChart, ShieldCheck, TrendingUp } from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';
import { RiskGauge } from '@/components/cards/RiskGauge';
import { ShapDriversCard } from '@/components/cards/ShapDriversCard';

export default function RiskPredictionPage({ params }: { params: { id: string } }) {
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);

  useEffect(() => {
    fetchPatientDetail(params.id).then(setPatient);
  }, [params.id]);

  if (!patient) return null;

  return (
    <div className="space-y-6">
      {/* Top Grid: Speedo Risk Gauge + 30-Day Trajectory */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-bold text-slate-900">Short-term Deterioration Risk</h3>
            <span className="text-[10px] font-bold text-rose-600 bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
              High Risk
            </span>
          </div>
          <RiskGauge
            score={patient.riskPercent}
            category={patient.riskCategory}
            horizonDays={patient.predictionHorizonDays}
            confidence={patient.confidenceScore}
          />
        </div>

        {/* 30-Day Risk Trajectory Chart */}
        <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-blue-600" />
                Risk Trajectory Forecast (Next 30 Days)
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Prognostic path with 95% Bayesian credible interval
              </p>
            </div>
            <div className="flex items-center gap-3 text-xs">
              <span className="flex items-center gap-1 font-semibold text-rose-600">
                <span className="w-2.5 h-2.5 rounded-full bg-rose-500 inline-block"></span> Predicted Risk
              </span>
              <span className="flex items-center gap-1 font-semibold text-slate-400">
                <span className="w-4 h-2 bg-rose-200 rounded inline-block"></span> 95% Prediction Interval
              </span>
            </div>
          </div>

          <div className="h-52 w-full">
            <svg viewBox="0 0 500 170" className="w-full h-full" preserveAspectRatio="none">
              {/* Shaded 95% Confidence Band */}
              <polygon
                points="40,90 110,80 180,72 250,68 320,55 390,52 460,45 460,110 390,120 320,125 250,135 180,140 110,148 40,150"
                fill="#fecdd3"
                fillOpacity="0.45"
              />

              {/* Grid Lines */}
              <line x1="40" y1="30" x2="480" y2="30" stroke="#f1f5f9" strokeDasharray="3 3" />
              <line x1="40" y1="70" x2="480" y2="70" stroke="#f1f5f9" strokeDasharray="3 3" />
              <line x1="40" y1="110" x2="480" y2="110" stroke="#f1f5f9" strokeDasharray="3 3" />
              <line x1="40" y1="150" x2="480" y2="150" stroke="#e2e8f0" />

              <text x="10" y="34" fontSize="10" fill="#94a3b8">1.0</text>
              <text x="10" y="74" fontSize="10" fill="#94a3b8">0.7</text>
              <text x="10" y="114" fontSize="10" fill="#94a3b8">0.4</text>
              <text x="10" y="154" fontSize="10" fill="#94a3b8">0.0</text>

              {/* Predicted Risk Curve */}
              <polyline
                fill="none"
                stroke="#e11d48"
                strokeWidth="2.5"
                points="40,120 110,108 180,98 250,92 320,82 390,78 460,68"
              />

              {/* Points & Labels */}
              {[
                { x: 40, y: 120, label: 'Today' },
                { x: 110, y: 108, label: 'D+3' },
                { x: 180, y: 98, label: 'D+7' },
                { x: 250, y: 92, label: 'D+10' },
                { x: 320, y: 82, label: 'D+14' },
                { x: 390, y: 78, label: 'D+21' },
                { x: 460, y: 68, label: 'D+30' },
              ].map((pt, i) => (
                <g key={i}>
                  <circle cx={pt.x} cy={pt.y} r="3.5" fill="#ffffff" stroke="#e11d48" strokeWidth="2" />
                  <text x={pt.x} y="166" fontSize="9" fill="#94a3b8" textAnchor="middle">
                    {pt.label}
                  </text>
                </g>
              ))}

              {/* High risk callout at D+14 */}
              <rect x="290" y="58" width="60" height="20" rx="4" fill="#be123c" />
              <text x="320" y="72" fontSize="9" fontWeight="bold" fill="#ffffff" textAnchor="middle">
                72% (D+14)
              </text>
            </svg>
          </div>
        </div>
      </div>

      {/* Feature Attribution (TreeSHAP) */}
      <ShapDriversCard drivers={patient.shapDrivers} />

      {/* Clinical Interpretation & Next Steps */}
      <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs">
        <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
          <FileText className="w-4 h-4 text-purple-600" />
          Prognostic Guidance &amp; Clinician Next Steps
        </h3>
        <div className="space-y-2.5 text-xs text-slate-700">
          <div className="p-3 bg-rose-50/70 border border-rose-200/60 rounded-xl flex items-start gap-2 text-rose-900 font-semibold">
            <AlertTriangle className="w-4 h-4 text-rose-600 mt-0.5 shrink-0" />
            <span>High probability (72%) of clinically significant worsening in next 14 days without therapeutic intervention.</span>
          </div>
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>Review recent glucose variability and evaluate post-prandial excursions.</span>
          </div>
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>Assess medication adherence and confirm recent dose changes.</span>
          </div>
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>Consider closer monitoring (next 1–2 weeks) with repeat lab assessment.</span>
          </div>
        </div>
      </div>
    </div>
  );
}
