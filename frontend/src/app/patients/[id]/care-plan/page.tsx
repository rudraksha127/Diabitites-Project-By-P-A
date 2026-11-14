'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import {
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  Calendar,
  Check,
  CheckCircle2,
  CheckSquare,
  Clock,
  Download,
  FileCheck,
  FileText,
  Heart,
  Pill,
  Plus,
  Printer,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  Stethoscope,
  TrendingDown,
  UserCheck,
  X,
} from 'lucide-react';
import { CompletePatientRecord } from '@/types/clinical';
import { fetchPatientDetail } from '@/lib/realDatasetService';
import { useToast } from '@/components/ui/Toast';

export default function CarePlanPage({ params }: { params: { id: string } }) {
  const patientId = params.id;
  const { toast } = useToast();
  const [patient, setPatient] = useState<CompletePatientRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newDetail, setNewDetail] = useState('');
  const [newAssignee, setNewAssignee] = useState('Dr. Priya Sharma');

  // Interactive task list state
  const [tasks, setTasks] = useState([
    {
      id: 1,
      text: 'Continue baseline Metformin 1000mg BD & Glimepiride 2mg OD',
      detail: 'Adherence verified at 88% through smart dispenser telemetry.',
      assignee: 'Anita Deshmukh (RN, CDE)',
      status: 'completed',
      date: 'Jul 28',
    },
    {
      id: 2,
      text: 'Continuous Glucose Monitoring (CGM) sensor re-alignment & 14-day sync',
      detail: 'Dexcom G7 pairing authenticated. Data Trust calibrated at 85% with continuous 5-min intervals.',
      assignee: 'Telehealth Tech Team',
      status: 'completed',
      date: 'Jul 30',
    },
    {
      id: 3,
      text: 'Review Glucotype & Initiate SGLT2i (Dapagliflozin 10mg OD) Titration',
      detail: 'Continuous glucose mean 178 mg/dL and HbA1c 8.2% indicate primary treatment resistance. Stepping up pharmacotherapy.',
      assignee: 'Dr. Priya Sharma (Endocrinologist)',
      status: 'pending',
      urgent: true,
      protocol: 'ESC-T2D-04',
    },
    {
      id: 4,
      text: 'Schedule Repeat HbA1c & Microalbuminuria / eGFR Panel',
      detail: 'Scheduled at Day +45 post titration to verify glycemic improvement and cardiorenal preservation.',
      assignee: 'Central Diagnostic Lab',
      status: 'pending',
      dueDate: 'Aug 25, 2025',
    },
    {
      id: 5,
      text: 'Multidisciplinary Lifestyle, Nutrition & Hypo-Awareness Counseling',
      detail: 'Target: Restrict carbohydrate intake to <130g/day and monitor nocturnal glucose dip.',
      assignee: 'Clinical Nutritionist',
      status: 'pending',
      dueDate: 'Aug 14, 2025',
    },
  ]);

  useEffect(() => {
    fetchPatientDetail(patientId).then((data) => {
      setPatient(data);
      setLoading(false);
    });
  }, [patientId]);

  const toggleTask = (id: number) => {
    setTasks((prev) =>
      prev.map((t) => {
        if (t.id === id) {
          const nextStatus = t.status === 'completed' ? 'pending' : 'completed';
          toast({
            type: nextStatus === 'completed' ? 'success' : 'info',
            title: nextStatus === 'completed' ? 'Clinical Item Completed' : 'Item Reopened',
            message: t.text,
          });
          return { ...t, status: nextStatus };
        }
        return t;
      })
    );
  };

  const handleAddTask = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    const newTask = {
      id: Date.now(),
      text: newTitle.trim(),
      detail: newDetail.trim() || 'Custom clinical care action item.',
      assignee: newAssignee,
      status: 'pending' as const,
      dueDate: 'Next Clinical Visit',
    };
    setTasks((prev) => [...prev, newTask]);
    setNewTitle('');
    setNewDetail('');
    setShowAddModal(false);
    toast({
      type: 'success',
      title: 'Action Item Added',
      message: 'New clinical intervention added to care protocol.',
    });
  };

  const completedCount = tasks.filter((t) => t.status === 'completed').length;
  const progressPercent = Math.round((completedCount / tasks.length) * 100);

  if (loading || !patient) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="flex items-center gap-3 text-slate-500 font-medium">
          <RefreshCw className="w-5 h-5 animate-spin text-blue-600" />
          <span>Synchronizing patient care plan & protocol status...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Top Protocol Status Banner */}
      <section className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="text-xs font-bold uppercase tracking-wider text-blue-600 bg-blue-50 px-2.5 py-0.5 rounded-full border border-blue-200/70">
              Protocol Execution Matrix
            </span>
            <span className="text-xs text-slate-400">•</span>
            <span className="text-xs text-rose-700 bg-rose-50 px-2.5 py-0.5 rounded-full font-bold border border-rose-200/70 flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-rose-500"></span>
              Escalated Deterioration Protocol v3.2
            </span>
          </div>
          <h1 className="text-xl font-bold text-slate-900 tracking-tight">
            Personalized Care Plan & Action Protocol
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Real-time algorithmic decision support synchronized with clinical EHR and continuous bio-signal telemetry for {patient.name} ({patient.id}).
          </p>
        </div>

        <div className="flex items-center gap-2.5 self-start md:self-center no-print">
          <Link
            href={`/patients/${patientId}/orders`}
            className="px-4 py-2 text-xs font-semibold rounded-xl bg-blue-600 hover:bg-blue-700 text-white shadow-sm shadow-blue-500/20 transition flex items-center gap-2"
          >
            <Pill className="w-3.5 h-3.5" />
            <span>Execute E-Prescription</span>
          </Link>
          <button
            onClick={() => window.print()}
            className="px-3.5 py-2 text-xs font-semibold rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-slate-700 shadow-2xs transition flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-slate-500" />
            <span>Export Plan (PDF)</span>
          </button>
        </div>
      </section>

      {/* 4 Bento KPI Cards */}
      <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* KPI 1: Plan Progress */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-500">Milestone Progress</span>
            <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200 tabular-nums">
              {progressPercent}% Done
            </span>
          </div>
          <div>
            <div className="flex items-baseline gap-2 mb-2">
              <span className="text-2xl font-black text-slate-900 tabular-nums">
                {completedCount} of {tasks.length}
              </span>
              <span className="text-xs text-slate-500">Actions Completed</span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
              <div
                className="bg-emerald-500 h-2 rounded-full transition-all duration-500"
                style={{ width: `${progressPercent}%` }}
              ></div>
            </div>
            <p className="text-[11px] text-slate-400 mt-2 font-mono">Next milestone cycle target: 14 Days</p>
          </div>
        </div>

        {/* KPI 2: Primary Clinical Target */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs flex flex-col justify-between">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500 mb-2">
            <Stethoscope className="w-4 h-4 text-blue-600" />
            <span>Primary Clinical Target</span>
          </div>
          <div>
            <p className="text-xs font-bold text-slate-800 leading-snug">
              Mitigate 14-day Glycemic Escalation &amp; Stabilize CV/Kidney Profile
            </p>
            <div className="mt-3 flex items-center gap-1.5 text-xs text-slate-500">
              <span className="w-2 h-2 rounded-full bg-rose-500"></span>
              <span>
                Deterioration probability:{' '}
                <strong className="text-rose-600 font-bold tabular-nums">
                  {patient.riskPercent}% (High)
                </strong>
              </span>
            </div>
          </div>
        </div>

        {/* KPI 3: Priority CDS Insight */}
        <div className="bg-amber-50/70 p-5 rounded-2xl border border-amber-200 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs font-bold text-amber-800 mb-1">
            <span className="flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-amber-600" />
              <span>MIND-DM CDS Advisory</span>
            </span>
            <span className="text-[10px] bg-amber-200 text-amber-900 px-1.5 py-0.5 rounded font-bold">
              Action Required
            </span>
          </div>
          <p className="text-xs text-amber-950 leading-relaxed mt-1 font-medium">
            Metformin suboptimal response detected (+18% mean glucose). Adjuvant{' '}
            <strong className="font-bold text-amber-950">SGLT2i (Dapagliflozin 10mg)</strong> recommended.
          </p>
        </div>

        {/* KPI 4: Next Multidisciplinary Review */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500 mb-1">
            <span className="flex items-center gap-1.5">
              <Calendar className="w-4 h-4 text-slate-400" />
              <span>Next Review Date</span>
            </span>
            <span className="text-[10px] bg-blue-50 text-blue-700 font-bold px-2 py-0.5 rounded">
              In 14 Days
            </span>
          </div>
          <div>
            <p className="text-base font-bold text-slate-800">August 15, 2025</p>
            <p className="text-[11px] text-slate-500 mt-1">
              Lead: Dr. Priya Sharma &amp; Anita Deshmukh (CDE)
            </p>
          </div>
        </div>
      </section>

      {/* Main Execution Grid */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Interactive Tasks Matrix (7 Cols) */}
        <div className="lg:col-span-7 space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs overflow-hidden">
            <div className="p-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/60">
              <div className="flex items-center gap-2.5">
                <div className="p-1.5 bg-blue-100 text-blue-700 rounded-lg">
                  <CheckSquare className="w-4 h-4" />
                </div>
                <div>
                  <h2 className="text-sm font-bold text-slate-900">
                    Active Care Interventions &amp; Clinical Action Items
                  </h2>
                  <p className="text-xs text-slate-500">
                    Live task execution status synchronized with EHR &amp; CGM streams
                  </p>
                </div>
              </div>
              <span className="text-xs font-semibold text-slate-700 bg-white border border-slate-200 px-2.5 py-1 rounded-lg">
                Protocol: ESC-T2D-04
              </span>
            </div>

            <div className="divide-y divide-slate-100">
              {tasks.map((task) => (
                <div
                  key={task.id}
                  onClick={() => toggleTask(task.id)}
                  className={`p-4 flex items-start gap-3.5 transition-colors cursor-pointer ${
                    task.status === 'completed'
                      ? 'bg-emerald-50/20 hover:bg-emerald-50/40'
                      : task.urgent
                      ? 'bg-rose-50/30 hover:bg-rose-50/50 border-l-4 border-rose-500'
                      : 'hover:bg-slate-50'
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={task.status === 'completed'}
                    onChange={() => {}}
                    className="mt-1 h-4 w-4 text-blue-600 rounded border-slate-300 focus:ring-blue-500 cursor-pointer"
                  />
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span
                          className={`text-xs font-semibold ${
                            task.status === 'completed'
                              ? 'line-through text-slate-400'
                              : 'text-slate-900'
                          }`}
                        >
                          {task.text}
                        </span>
                        {task.urgent && task.status !== 'completed' && (
                          <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-rose-100 text-rose-700">
                            Urgent
                          </span>
                        )}
                      </div>
                      <span
                        className={`text-[11px] font-semibold px-2 py-0.5 rounded ${
                          task.status === 'completed'
                            ? 'bg-emerald-100 text-emerald-800'
                            : 'bg-amber-100 text-amber-800'
                        }`}
                      >
                        {task.status === 'completed'
                          ? `Done (${task.date || 'Recent'})`
                          : task.dueDate
                          ? `Due ${task.dueDate}`
                          : 'Action Required'}
                      </span>
                    </div>

                    <p className="text-xs text-slate-500 mt-1 leading-relaxed">{task.detail}</p>

                    <div className="flex items-center gap-3 mt-2 text-[11px] text-slate-500">
                      <span className="flex items-center gap-1.5">
                        <UserCheck className="w-3.5 h-3.5 text-slate-400" />
                        {task.assignee}
                      </span>
                      {task.protocol && (
                        <>
                          <span>•</span>
                          <span className="font-mono text-blue-600 font-semibold">{task.protocol}</span>
                        </>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="p-3 bg-slate-50/80 border-t border-slate-100 flex items-center justify-between no-print">
              <span className="text-xs text-slate-500">
                Click any row to toggle execution status
              </span>
              <button
                onClick={() => setShowAddModal(true)}
                className="text-xs font-semibold text-blue-600 hover:text-blue-700 flex items-center gap-1 bg-white border border-slate-200 px-3 py-1.5 rounded-lg shadow-2xs transition"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Add Custom Action</span>
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Recommended Guidelines & Protocol Rationale (5 Cols) */}
        <div className="lg:col-span-5 space-y-4">
          {/* ADA / RSSDI Guidelines Alignment Card */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs space-y-4">
            <div className="flex items-center gap-2">
              <div className="p-1.5 bg-indigo-50 text-indigo-600 rounded-lg">
                <FileCheck className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-bold text-slate-900">
                Guideline Alignment (ADA / RSSDI 2025)
              </h3>
            </div>

            <div className="space-y-3 text-xs">
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <span className="font-bold text-slate-800 block mb-1">
                  Step 1: Metformin Failure Detection
                </span>
                <p className="text-slate-600 leading-relaxed">
                  Patient exhibits sustained HbA1c &gt; 8.0% despite Metformin 1000mg BD adherence (88%). Guideline consensus dictates immediate dual-combination therapy.
                </p>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <span className="font-bold text-slate-800 block mb-1">
                  Step 2: Second-Line Agent Selection
                </span>
                <p className="text-slate-600 leading-relaxed">
                  Given borderline eGFR (88 mL/min/1.73m²) and moderate cardiorenal risk, SGLT2 inhibitors provide proven glycemic control and organ protection.
                </p>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <span className="font-bold text-slate-800 block mb-1">
                  Step 3: Hypoglycemia Surveillance
                </span>
                <p className="text-slate-600 leading-relaxed">
                  Concomitant Sulfonylurea (Glimepiride) dose requires active downward titration if fasting glucose falls below 90 mg/dL.
                </p>
              </div>
            </div>
          </div>

          {/* Quick Prescribing Action Card */}
          <div className="bg-slate-900 text-white rounded-2xl p-5 shadow-sm space-y-3">
            <div className="flex items-center gap-2 text-cyan-400 text-xs font-bold uppercase tracking-wider">
              <ShieldAlert className="w-4 h-4" />
              <span>Direct E-Prescribing Action</span>
            </div>
            <h4 className="text-base font-bold">Initiate Farxiga (Dapagliflozin) 10mg</h4>
            <p className="text-xs text-slate-300 leading-relaxed">
              Algorithmic step-up order prepared with 30-day supply and pre-configured patient counseling warnings.
            </p>
            <Link
              href={`/patients/${patientId}/orders`}
              className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-xl transition"
            >
              <span>Review Order &amp; Sign</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Add Custom Clinical Action Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-slate-200 max-w-md w-full p-5 space-y-4 shadow-2xl animate-slide-in">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-slate-900">Add Clinical Care Action</h3>
              <button
                onClick={() => setShowAddModal(false)}
                className="text-slate-400 hover:text-slate-600 p-1"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleAddTask} className="space-y-3 text-xs">
              <div>
                <label className="block text-slate-600 font-bold mb-1">Action Title</label>
                <input
                  type="text"
                  required
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  placeholder="e.g., Schedule microalbuminuria urine test"
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-slate-600 font-bold mb-1">Clinical Details & Instructions</label>
                <textarea
                  rows={2}
                  value={newDetail}
                  onChange={(e) => setNewDetail(e.target.value)}
                  placeholder="Clinical indication and guidelines..."
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-slate-600 font-bold mb-1">Assignee</label>
                <select
                  value={newAssignee}
                  onChange={(e) => setNewAssignee(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option>Dr. Priya Sharma (Endocrinologist)</option>
                  <option>Anita Deshmukh (RN, CDE)</option>
                  <option>Clinical Nutritionist</option>
                  <option>Central Diagnostic Lab</option>
                </select>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-3.5 py-2 text-slate-600 font-semibold hover:bg-slate-100 rounded-xl transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl transition shadow-xs"
                >
                  Save to Care Plan
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
