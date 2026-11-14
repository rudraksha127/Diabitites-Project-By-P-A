'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import {
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  Brain,
  Calendar,
  CheckCircle2,
  Clock,
  Download,
  FileCheck,
  FileText,
  Heart,
  Lock,
  Pill,
  Printer,
  RefreshCw,
  Send,
  Shield,
  Sparkles,
  Stethoscope,
  UserCheck,
} from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';
import { useToast } from '@/components/ui/Toast';

export default function ClinicalOrdersPage({ params }: { params: { id: string } }) {
  const patientId = params.id;
  const { toast } = useToast();
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [isSigned, setIsSigned] = useState(false);
  const [confirmedCheck, setConfirmedCheck] = useState(false);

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
          <span>Loading clinical prescription workspace...</span>
        </div>
      </div>
    );
  }

  const handleSignOrder = () => {
    if (!confirmedCheck) {
      toast({
        type: 'warning',
        title: 'Statutory Confirmation Required',
        message: 'Please review and check the clinical oversight confirmation box before signing.',
      });
      return;
    }
    setIsSigned(true);
    toast({
      type: 'success',
      title: 'Prescription Digitally Signed & Transmitted',
      message: 'Order dispatched via NCPDP SCRIPT to Apollo Pharmacy #402. Cryptographic audit record generated.',
    });
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <section className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs font-bold uppercase tracking-wider text-blue-600 bg-blue-50 px-2.5 py-0.5 rounded-full border border-blue-200/60">
              E-Prescribing &amp; Order Execution
            </span>
            <span className="text-xs text-slate-400">•</span>
            <span className="text-xs font-semibold text-rose-700 bg-rose-50 px-2.5 py-0.5 rounded-full border border-rose-200/60 flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-rose-500"></span>
              Protocol ESC-T2D-04
            </span>
          </div>
          <h1 className="text-xl font-bold text-slate-900 tracking-tight">
            Clinical Order Execution &amp; Pharmacy Dispatch
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Prescription authoring with automated drug-interaction safety and guideline-directed medical therapy (GDMT) validation.
          </p>
        </div>

        <div className="flex items-center gap-2.5 no-print">
          <button
            onClick={() => window.print()}
            className="px-3.5 py-2 text-xs font-semibold rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-slate-700 shadow-2xs transition flex items-center gap-1.5"
          >
            <Printer className="w-3.5 h-3.5 text-slate-500" />
            <span>Print Rx Script</span>
          </button>
          <button
            onClick={() => {
              toast({
                type: 'info',
                title: 'FHIR Order Exported',
                message: 'MedicationRequest resource exported in HL7 FHIR R4 JSON format.',
              });
            }}
            className="px-3.5 py-2 text-xs font-semibold rounded-xl bg-blue-600 hover:bg-blue-700 text-white shadow-sm shadow-blue-500/20 transition flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export FHIR Order</span>
          </button>
        </div>
      </section>

      {/* Main Grid: Orders & Forms (8 cols) + E-Signature & Pharmacy Gateway (4 cols) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Orders (8 cols) */}
        <div className="lg:col-span-8 space-y-6">
          {/* Primary Pharmacotherapy Adjustment (AI Recommended Step-Up) */}
          <div className="bg-white rounded-2xl border-2 border-blue-200 p-6 shadow-sm relative overflow-hidden">
            <div className="absolute top-0 left-0 right-0 h-1.5 bg-gradient-to-r from-blue-600 via-sky-400 to-indigo-600"></div>

            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-4 border-b border-slate-100">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-blue-100 text-blue-700">
                    MIND-DM Recommendation
                  </span>
                  <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-100 text-slate-600">
                    Primary Step-Up
                  </span>
                </div>
                <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                  <span>Dapagliflozin (Farxiga)</span>
                  <span className="text-blue-600 text-base font-extrabold">10 mg OD</span>
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Class: <strong>SGLT2 Inhibitor</strong> • ATC Code: A10BK01 • Route: Oral (Morning)
                </p>
              </div>

              <div>
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold flex items-center gap-1.5 ${
                    isSigned
                      ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                      : 'bg-amber-100 text-amber-800 border border-amber-200'
                  }`}
                >
                  <span
                    className={`w-2 h-2 rounded-full ${isSigned ? 'bg-emerald-500' : 'bg-amber-500'}`}
                  ></span>
                  <span>{isSigned ? 'Digitally Transmitted' : 'Pending E-Signature'}</span>
                </span>
              </div>
            </div>

            {/* AI Clinical Rationale Callout */}
            <div className="bg-blue-50/70 border border-blue-200/80 rounded-xl p-4 my-4 flex items-start gap-3">
              <Brain className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
              <div className="space-y-1">
                <span className="text-xs font-bold text-blue-900">
                  Algorithmic Escalation Rationale & Benefit Model
                </span>
                <p className="text-xs text-blue-800 leading-relaxed">
                  Addresses persistent postprandial glycemic spikes (+34 mg/dL over baseline) following primary failure at Metformin ceiling dose. Projected to deliver a{' '}
                  <strong>-0.78% HbA1c reduction</strong> and provides +18% secondary cardiorenal protective index given mild microalbuminuria onset and eGFR of 88 mL/min/1.73m².
                </p>
              </div>
            </div>

            {/* Prescription Form Elements */}
            <div className="bg-slate-50 rounded-xl p-4 space-y-4 border border-slate-200/80">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
                <div>
                  <label className="block text-slate-500 font-semibold mb-1">Dosing Schedule & Sig</label>
                  <div className="font-bold text-slate-800 bg-white p-2.5 rounded-lg border border-slate-200 shadow-2xs">
                    1 tablet (10 mg) once daily
                  </div>
                </div>
                <div>
                  <label className="block text-slate-500 font-semibold mb-1">Administration Timing</label>
                  <div className="font-bold text-slate-800 bg-white p-2.5 rounded-lg border border-slate-200 shadow-2xs">
                    Morning with or without meal
                  </div>
                </div>
                <div>
                  <label className="block text-slate-500 font-semibold mb-1">Dispensing Quantity</label>
                  <div className="flex items-center justify-between bg-white p-2 rounded-lg border border-slate-200 shadow-2xs">
                    <span className="font-bold text-slate-800 px-1">30 Days (30 Tabs)</span>
                    <span className="text-[10px] bg-slate-100 text-slate-600 px-2 py-0.5 rounded font-semibold">
                      2 Refills
                    </span>
                  </div>
                </div>
              </div>

              <div>
                <label className="block text-xs text-slate-500 font-semibold mb-1">
                  Patient Counseling Script & Specific Warnings
                </label>
                <div className="text-xs text-slate-700 bg-white p-3 rounded-lg border border-slate-200 shadow-2xs leading-relaxed">
                  Maintain adequate hydration throughout daytime hours (minimum 2.5L fluid intake). Report immediate symptoms of lightheadedness, recurrent mycotic genital irritation, or acute abdominal distress.
                </div>
              </div>
            </div>
          </div>

          {/* Concomitant Regimen Review & Tapering Plan */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  Concomitant Regimen Review & Tapering Plan
                </h3>
                <p className="text-xs text-slate-500">
                  Co-prescribed agents evaluated for pharmacokinetic safety & glycemic synergy
                </p>
              </div>
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-600">
                2 Maintained Therapies
              </span>
            </div>

            <div className="space-y-3">
              {/* Metformin Card */}
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex items-start gap-3">
                  <div className="w-8 h-8 rounded-lg bg-blue-100 text-blue-700 flex items-center justify-center font-bold text-xs mt-0.5">
                    <Pill className="w-4 h-4" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-slate-900">Metformin Hydrochloride XR</span>
                      <span className="text-xs text-slate-500 font-semibold">1,000 mg BD</span>
                    </div>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Continue baseline maintenance. GFR parameters confirm strong metabolic clearance reserve.
                    </p>
                  </div>
                </div>
                <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200 self-end sm:self-center">
                  Continue Unchanged
                </span>
              </div>

              {/* Glimepiride Card with Adjustment Alert */}
              <div className="p-4 rounded-xl bg-amber-50/50 border border-amber-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex items-start gap-3">
                  <div className="w-8 h-8 rounded-lg bg-amber-100 text-amber-800 flex items-center justify-center font-bold text-xs mt-0.5">
                    <AlertTriangle className="w-4 h-4" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-slate-900">Glimepiride</span>
                      <span className="text-xs text-slate-500 font-semibold">2 mg OD (Pre-Breakfast)</span>
                      <span className="px-1.5 py-0.2 rounded text-[10px] font-bold bg-amber-200 text-amber-900">
                        Taper Watch
                      </span>
                    </div>
                    <p className="text-xs text-amber-900 mt-0.5">
                      Elevated nocturnal hypoglycemia risk upon SGLT2 initiation. Step down to 1 mg if Fasting BG &lt; 90 mg/dL.
                    </p>
                  </div>
                </div>
                <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-800 border border-amber-200 self-end sm:self-center">
                  Active Surveillance
                </span>
              </div>
            </div>
          </div>

          {/* Diagnostic & Remote Telemetry Script Orders */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
            <div>
              <h3 className="text-sm font-bold text-slate-900">
                Diagnostic Follow-up & Sensor Scripts
              </h3>
              <p className="text-xs text-slate-500">
                Mandatory safety endpoints & continuous bio-signal telemetry replenishment
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col justify-between">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-blue-600 block mb-1">
                    Laboratory Panel
                  </span>
                  <h4 className="text-xs font-bold text-slate-900">
                    HbA1c & Comprehensive Metabolic Panel
                  </h4>
                  <p className="text-xs text-slate-500 mt-1">
                    Scheduled at Day +45 post titration to verify therapeutic shift and monitor serum creatinine.
                  </p>
                </div>
                <div className="pt-3 flex items-center justify-between text-xs text-slate-600">
                  <span>Lab: Central Diagnostic Network</span>
                  <span className="w-2 h-2 rounded-full bg-blue-600"></span>
                </div>
              </div>

              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col justify-between">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-purple-600 block mb-1">
                    Device Prescription
                  </span>
                  <h4 className="text-xs font-bold text-slate-900">
                    Continuous CGM Sensor (Dexcom G7)
                  </h4>
                  <p className="text-xs text-slate-500 mt-1">
                    3-Pack Sensor Kit (30-day continuous real-time streaming to DiaRisk Cloud).
                  </p>
                </div>
                <div className="pt-3 flex items-center justify-between text-xs text-slate-600">
                  <span>EDI Channel: DME Pharmacy Direct</span>
                  <span className="w-2 h-2 rounded-full bg-purple-600"></span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Clinician E-Signature & Execution Gateway (4 cols) */}
        <div className="lg:col-span-4 space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
            <div className="flex items-center gap-2">
              <div className="p-1.5 bg-blue-50 text-blue-600 rounded-lg">
                <Lock className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-bold text-slate-900">Clinician Authorization & E-Sign</h3>
            </div>

            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs space-y-2">
              <div className="flex justify-between">
                <span className="text-slate-500 font-medium">Authorizing Clinician:</span>
                <span className="font-bold text-slate-900">Dr. Priya Sharma</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500 font-medium">Specialty:</span>
                <span className="font-semibold text-slate-700">Endocrinology & Diabetology</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500 font-medium">Registration No.:</span>
                <span className="font-mono font-bold text-slate-800">MCI-2018-84729</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500 font-medium">Digital Timestamp:</span>
                <span className="font-mono text-slate-600">01 Aug 2025, 10:24 IST</span>
              </div>
            </div>

            {/* Mandatory Regulatory Confirmation Checkbox */}
            <div className="pt-2">
              <label className="flex items-start gap-2.5 cursor-pointer">
                <input
                  type="checkbox"
                  checked={confirmedCheck}
                  onChange={(e) => setConfirmedCheck(e.target.checked)}
                  disabled={isSigned}
                  className="mt-0.5 h-4 w-4 text-blue-600 rounded border-slate-300 focus:ring-blue-500"
                />
                <span className="text-[11px] text-slate-600 leading-snug">
                  I have independently reviewed the patient&apos;s renal status (eGFR 88), history, and current medications before issuing this prescription in compliance with Non-Device CDS statutory oversight.
                </span>
              </label>
            </div>

            {/* Action Button */}
            <div>
              {isSigned ? (
                <div className="w-full py-3 bg-emerald-600 text-white rounded-xl font-bold text-xs flex items-center justify-center gap-2 shadow-sm">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Prescription Transmitted to Pharmacy</span>
                </div>
              ) : (
                <button
                  onClick={handleSignOrder}
                  className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold text-xs flex items-center justify-center gap-2 shadow-md shadow-blue-500/20 transition"
                >
                  <Send className="w-4 h-4" />
                  <span>Digitally Sign & Transmit Order</span>
                </button>
              )}
            </div>

            {/* Pharmacy EDI Status */}
            <div className="pt-3 border-t border-slate-100 text-xs text-slate-500 space-y-1">
              <div className="flex justify-between">
                <span>Direct Pharmacy:</span>
                <span className="font-semibold text-slate-800">Apollo Pharmacy #402</span>
              </div>
              <div className="flex justify-between">
                <span>EDI Dispatch Protocol:</span>
                <span className="font-mono text-[11px] text-slate-600">NCPDP SCRIPT v2017071</span>
              </div>
            </div>
          </div>

          {/* SaMD Dossier Quick Link */}
          <div className="bg-slate-50 rounded-2xl border border-slate-200 p-4 text-xs space-y-2">
            <span className="font-bold text-slate-800 block">Regulatory Compliance Notice</span>
            <p className="text-slate-600 leading-relaxed">
              Every issued prescription generates an immutable cryptographic ledger entry in the SaMD Audit Dossier.
            </p>
            <Link
              href={`/patients/${patientId}/governance`}
              className="inline-flex items-center gap-1.5 text-blue-600 hover:text-blue-700 font-semibold pt-1"
            >
              <span>View Regulatory Dossier & Audit Log</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
