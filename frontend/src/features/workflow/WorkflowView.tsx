import { type FC, useState } from 'react';
import {
  Database,
  ShieldCheck,
  Activity,
  Pill,
  Binary,
  Cpu,
  AlertTriangle,
  Stethoscope,
  ClipboardList,
  CheckCircle2,
  ArrowRight,
  ChevronRight,
  Layers,
  Sparkles,
} from 'lucide-react';

interface Stage {
  id: string;
  number: string;
  title: string;
  subtitle: string;
  icon: typeof Database;
  description: string;
  technicalSpecs: { label: string; value: string }[];
  deliverables: string[];
  status: 'COMPLETED' | 'ACTIVE' | 'GOVERNED';
}

const RESEARCH_STAGES: Stage[] = [
  {
    id: 'stage-1',
    number: '01',
    title: 'Multi-Source Clinical Ingestion',
    subtitle: 'Track A (CGM) & Track B (Longitudinal EHR)',
    icon: Database,
    description:
      'Harmonizes continuous glucose telemetry from Shanghai T1DM sensors alongside 5,000 patient longitudinal records from the Synthetic Indian T2D Cohort (59,774 clinical encounters).',
    technicalSpecs: [
      { label: 'CGM Sampling Rate', value: '15-minute intervals' },
      { label: 'Longitudinal Span', value: '24 months retrospective' },
      { label: 'Ingestion Protocol', value: 'ABDM M1/M2/M3 & FHIR R4' },
      { label: 'De-identification', value: 'HMAC-SHA256 salted pseudonyms' },
    ],
    deliverables: ['canonical_pipeline.py', 'pii_scrubber.py', 'shanghai_t1dm.parquet', 'synth_india_t2d.parquet'],
    status: 'COMPLETED',
  },
  {
    id: 'stage-2',
    number: '02',
    title: 'Signal Quality & Noise Conditioning',
    subtitle: 'Sensor Anomaly & Non-Physiological Filter',
    icon: ShieldCheck,
    description:
      'Detects sensor compressions, dropouts, motion artifacts, and non-physiological rate-of-change spikes without erasing biological hypoglycemia episodes.',
    technicalSpecs: [
      { label: 'Rate-of-Change Limit', value: '±4.0 mg/dL per min' },
      { label: 'PISA Detector', value: 'Phase-Inversion Sleep Artifact' },
      { label: 'Data Quality Gate', value: '85% completeness threshold' },
      { label: 'Quality Score SLA', value: 'Automated per-session index' },
    ],
    deliverables: ['rate_of_change.py', 'pisa_candidates.py', 'quality_assessor.py'],
    status: 'COMPLETED',
  },
  {
    id: 'stage-3',
    number: '03',
    title: 'Temporal Missingness & Imputation',
    subtitle: 'Observation Process & Mask Engineering',
    icon: Activity,
    description:
      'Models irregular clinical visit intervals and missing observations explicitly using indicator masks and elapsed-time deltas rather than naive mean imputation.',
    technicalSpecs: [
      { label: 'Imputation Engine', value: 'MICE & missForest Benchmarked' },
      { label: 'Temporal Delta', value: 'Δt since last laboratory test' },
      { label: 'Max Imputation Gap', value: '180 days (stale flagged)' },
      { label: 'Abstention Trigger', value: '>540 days without HbA1c' },
    ],
    deliverables: ['imputation_engine.py', 'missingness_masks.py', 'benchmark_missingness.py'],
    status: 'COMPLETED',
  },
  {
    id: 'stage-4',
    number: '04',
    title: 'Medication Exposure & Temporal Dynamics',
    subtitle: '5-Tier Prescription Semantics & ATC Coding',
    icon: Pill,
    description:
      'Transforms unstructured outpatient medication histories into 5-tier verified semantics, accounting for drug classes, titration dates, adherence posterior, and Jan Aushadhi generic equivalents.',
    technicalSpecs: [
      { label: 'Semantic Standard', value: 'WHO ATC & RxNorm CUI' },
      { label: 'Classes Modeled', value: 'Biguanides, SGLT2i, GLP-1RA, SU, Insulin' },
      { label: 'Adherence Metric', value: 'Bayesian PDC (Proportion Days Covered)' },
      { label: 'Cost Optimization', value: 'PMBJP Jan Aushadhi Generic Map' },
    ],
    deliverables: ['medication_channel.py', 'temporal_fusion.py', 'cost_optimizer.py'],
    status: 'COMPLETED',
  },
  {
    id: 'stage-5',
    number: '05',
    title: '36-Feature Vector Engineering',
    subtitle: 'Longitudinal Trajectory & Phenotype Alignment',
    icon: Binary,
    description:
      'Extracts a frozen 36-dimensional feature representation combining glycaemic drift, baseline metabolic control, diurnal variability, and Indian phenotype contextual factors.',
    technicalSpecs: [
      { label: 'Feature Dimensionality', value: '36 normalized floats' },
      { label: 'Glycaemic Drift', value: 'Pre-index HbA1c slope (% / yr)' },
      { label: 'Variability Metrics', value: 'CV (%), TIR (70-180), TAR, TBR' },
      { label: 'Reproducibility', value: 'Deterministic feature hashing' },
    ],
    deliverables: ['feature_extractor.py', 'temporal_windows.py', 'schemas/feature_vector.json'],
    status: 'COMPLETED',
  },
  {
    id: 'stage-6',
    number: '06',
    title: 'Model Inference & Calibrated Risk',
    subtitle: 'Parsimonious GBDT Champion & Conformal Uncertainty',
    icon: Cpu,
    description:
      'Evaluates candidate models (GBDT, LSTM, GRU, Neural ODE), selecting the parsimonious CatBoost champion. Deploys validation-only temperature scaling (T=0.849) and conformal 90% prediction sets.',
    technicalSpecs: [
      { label: 'Champion Architecture', value: 'CatBoost (Depth 3, 400 trees)' },
      { label: 'Calibration Method', value: 'Temperature Scaling (T=0.849)' },
      { label: 'Uncertainty SLA', value: 'Conformal alpha=0.10 (>=90% coverage)' },
      { label: 'Inference Latency', value: '<5ms in-process CPU execution' },
    ],
    deliverables: ['service.py', 'catboost_model.py', 'conformal_abstention.py'],
    status: 'COMPLETED',
  },
  {
    id: 'stage-7',
    number: '07',
    title: 'Early Warnings & Multi-Organ Escalation',
    subtitle: 'Cardiovascular, Renal & Retinopathy Predictors',
    icon: AlertTriangle,
    description:
      'Flags imminent 30-day glycemic deterioration and projects multi-organ complication trajectories across 10-year cardiovascular risk, CKD stage transitions, and diabetic retinopathy likelihood.',
    technicalSpecs: [
      { label: 'Prediction Horizon', value: '7-day short-term & 30-day trajectory' },
      { label: 'Organ Systems', value: 'Cardiovascular, Renal (eGFR), Retinal' },
      { label: 'Early Warnings', value: 'Glycemic drift, non-adherence alerts' },
      { label: 'Alarm Ceiling', value: 'Red alerts <= 3-5% of encounters' },
    ],
    deliverables: ['risk_engine.py', 'organ_speedometer.py', 'alerts_service.py'],
    status: 'COMPLETED',
  },
  {
    id: 'stage-8',
    number: '08',
    title: 'Clinical Review & Closed-Loop Care Plan',
    subtitle: 'Non-Device CDS Governance & Bilingual Handouts',
    icon: Stethoscope,
    description:
      'Empowers the treating Registered Medical Practitioner with explainable TreeSHAP attributions, structured SOAP consultation summaries, what-if medication simulators, and patient care checklists.',
    technicalSpecs: [
      { label: 'Regulatory Class', value: 'US FDA 520(o) / CDSCO MDR 2017 Non-Device' },
      { label: 'Explainability', value: 'Observational non-causal TreeSHAP' },
      { label: 'Clinical Output', value: 'Automated SOAP Notes & PMBJP generic options' },
      { label: 'Patient Handout', value: 'English & Hindi bilingual instructions' },
    ],
    deliverables: ['soap_generator.py', 'handout_builder.py', 'StatutoryDisclaimer.tsx'],
    status: 'GOVERNED',
  },
];

interface WorkflowViewProps {
  onSelectPatient?: (patientId: string) => void;
  onNavigateToDashboard?: () => void;
}

export const WorkflowView: FC<WorkflowViewProps> = ({
  onSelectPatient,
  onNavigateToDashboard,
}) => {
  const [selectedStage, setSelectedStage] = useState<string>('stage-6');
  const activeStage = RESEARCH_STAGES.find((s) => s.id === selectedStage) || RESEARCH_STAGES[5];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-clinical">
      {/* Top Banner */}
      <header className="bg-white border-b border-slate-200 px-6 py-4 sticky top-0 z-30 shadow-xs">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="px-2 py-0.5 text-xs font-bold bg-blue-100 text-blue-800 rounded">
                RESEARCH PIPELINE ARCHITECTURE
              </span>
              <span className="text-xs text-slate-500 font-mono">MIND-DM v2.0 • FDA 520(o) Non-Device CDS</span>
            </div>
            <h1 className="text-xl md:text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <Layers className="w-6 h-6 text-blue-600" />
              Medication-Aware Longitudinal Diabetes Research Workflow
            </h1>
          </div>

          <div className="flex items-center gap-2">
            {onNavigateToDashboard && (
              <button
                onClick={onNavigateToDashboard}
                className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg shadow-xs transition-colors"
              >
                <Sparkles className="w-4 h-4" />
                Open DiaRisk Clinical Dashboard
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8 flex-1 w-full space-y-8">
        {/* Pipeline Overview Introduction */}
        <section className="bg-gradient-to-br from-indigo-900 via-slate-900 to-blue-950 text-white rounded-2xl p-6 md:p-8 shadow-md">
          <div className="max-w-3xl space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/20 text-blue-300 text-xs font-semibold border border-blue-400/30">
              <Activity className="w-3.5 h-3.5" />
              8-Stage Evidence-Based ML Pipeline
            </div>
            <h2 className="text-2xl md:text-3xl font-bold tracking-tight text-white">
              From Raw Continuous Telemetry to Actionable Clinical Decision Support
            </h2>
            <p className="text-slate-300 text-sm leading-relaxed">
              MIND-DM operates across eight tightly verified stages—from asynchronous sensor quality conditioning
              and 5-tier medication semantics through to temperature-scaled GBDT inference and statutory non-device
              care plan formulation.
            </p>
          </div>

          {/* Key Metric Highlights */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6 pt-6 border-t border-slate-800">
            <div>
              <div className="text-2xl font-extrabold text-white font-mono">59,774</div>
              <div className="text-xs text-slate-400">Longitudinal Encounters</div>
            </div>
            <div>
              <div className="text-2xl font-extrabold text-emerald-400 font-mono">T = 0.849</div>
              <div className="text-xs text-slate-400">Calibrated Temperature</div>
            </div>
            <div>
              <div className="text-2xl font-extrabold text-blue-400 font-mono">&ge; 90.0%</div>
              <div className="text-xs text-slate-400">Conformal Coverage SLA</div>
            </div>
            <div>
              <div className="text-2xl font-extrabold text-amber-400 font-mono">&lt; 5 ms</div>
              <div className="text-xs text-slate-400">In-Process Inference Latency</div>
            </div>
          </div>
        </section>

        {/* Interactive 8-Stage Flow Ribbon */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-600 flex items-center gap-2">
              <ClipboardList className="w-4 h-4 text-slate-500" />
              Select Pipeline Stage to Inspect Architecture
            </h3>
            <span className="text-xs text-slate-500">Stage {activeStage.number} of 08</span>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-2">
            {RESEARCH_STAGES.map((stage) => {
              const Icon = stage.icon;
              const isSelected = stage.id === selectedStage;
              return (
                <button
                  key={stage.id}
                  onClick={() => setSelectedStage(stage.id)}
                  className={`text-left p-3 rounded-xl border transition-all flex flex-col justify-between ${
                    isSelected
                      ? 'bg-blue-600 text-white border-blue-600 shadow-md ring-2 ring-blue-400/40'
                      : 'bg-white text-slate-700 border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-center justify-between w-full mb-2">
                    <span
                      className={`text-xs font-mono font-bold px-1.5 py-0.5 rounded ${
                        isSelected ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-600'
                      }`}
                    >
                      {stage.number}
                    </span>
                    <Icon className={`w-4 h-4 ${isSelected ? 'text-white' : 'text-blue-600'}`} />
                  </div>
                  <div className="font-bold text-xs truncate w-full">{stage.title}</div>
                </button>
              );
            })}
          </div>
        </section>

        {/* Selected Stage Deep-Dive Card */}
        <section className="bg-white rounded-2xl border border-slate-200 p-6 md:p-8 shadow-xs grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-6">
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <span className="text-xs font-mono font-bold text-blue-600 bg-blue-50 px-2 py-0.5 rounded">
                  STAGE {activeStage.number}
                </span>
                <span className="text-xs font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  {activeStage.status}
                </span>
              </div>
              <h2 className="text-2xl font-bold text-slate-900">{activeStage.title}</h2>
              <p className="text-sm font-semibold text-slate-500">{activeStage.subtitle}</p>
              <p className="text-sm text-slate-700 leading-relaxed pt-2">{activeStage.description}</p>
            </div>

            {/* Technical Specifications Matrix */}
            <div className="space-y-3 pt-4 border-t border-slate-100">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Core Engineering Invariants & Parameters
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {activeStage.technicalSpecs.map((spec, i) => (
                  <div key={i} className="p-3 bg-slate-50 rounded-lg border border-slate-100">
                    <div className="text-xs text-slate-500">{spec.label}</div>
                    <div className="text-sm font-semibold text-slate-800 font-mono mt-0.5">{spec.value}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right Column: Code Deliverables & Actions */}
          <div className="space-y-6 lg:border-l lg:border-slate-100 lg:pl-8">
            <div className="space-y-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                Verified Artifacts & Modules
              </h4>
              <ul className="space-y-2">
                {activeStage.deliverables.map((del, i) => (
                  <li key={i} className="flex items-center gap-2 text-xs font-mono text-slate-700 bg-slate-50 px-2.5 py-1.5 rounded border border-slate-100">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-500" />
                    {del}
                  </li>
                ))}
              </ul>
            </div>

            <div className="p-4 rounded-xl bg-blue-50 border border-blue-100 space-y-2">
              <div className="text-xs font-bold text-blue-900">Clinical Verification Ready</div>
              <p className="text-xs text-blue-700 leading-relaxed">
                Stage {activeStage.number} outputs feed directly into the individual patient review workspace with 10 pre-loaded diverse clinical phenotypes.
              </p>
              {onSelectPatient && (
                <button
                  onClick={() => onSelectPatient('DP001234')}
                  className="w-full mt-2 inline-flex items-center justify-center gap-1.5 px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-lg transition-colors"
                >
                  Inspect in Patient Workspace
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          </div>
        </section>

        {/* Cohort & Patient Phenotype Quick Directory */}
        <section className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-xs">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div>
              <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Activity className="w-4 h-4 text-blue-600" />
                Validation Patient Cohort (10 Clinical Phenotypes)
              </h3>
              <p className="text-xs text-slate-500">
                Ground-truth synthetic clinical records covering controlled, escalating, erratic CGM, and polypharmacy phenotypes.
              </p>
            </div>
            {onNavigateToDashboard && (
              <button
                onClick={onNavigateToDashboard}
                className="text-xs font-bold text-blue-600 hover:text-blue-700 flex items-center gap-1"
              >
                View Full Outpatient Roster
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3 pt-2">
            {[
              { id: 'DP001234', name: 'Mr. Rajesh Kumar', age: 56, hba1c: 8.2, status: 'HIGH_RISK', tag: 'Deteriorating' },
              { id: 'DP002847', name: 'Mrs. Sunita Patel', age: 62, hba1c: 9.1, status: 'CRITICAL', tag: 'CGM Nocturnal' },
              { id: 'DP003921', name: 'Mr. Vikram Verma', age: 48, hba1c: 7.4, status: 'MODERATE', tag: 'Inpatient Post-op' },
              { id: 'DP004102', name: 'Mrs. Meena Sharma', age: 52, hba1c: 6.8, status: 'LOW_RISK', tag: 'Controlled' },
              { id: 'DP005319', name: 'Mr. Amit Deshmukh', age: 65, hba1c: 8.8, status: 'HIGH_RISK', tag: 'Renal Decline' },
              { id: 'DP006890', name: 'Mr. Harish Chandra', age: 71, hba1c: 8.5, status: 'CRITICAL', tag: 'Polypharmacy' },
              { id: 'DP007421', name: 'Mrs. Anita Nair', age: 43, hba1c: 7.9, status: 'MODERATE', tag: 'Early T2D' },
              { id: 'DP008932', name: 'Mr. Ramesh Patel', age: 59, hba1c: 9.4, status: 'CRITICAL', tag: 'Severe Insulin' },
              { id: 'DP009115', name: 'Mrs. Kavita Rao', age: 67, hba1c: 7.1, status: 'LOW_RISK', tag: 'Stable SGLT2i' },
              { id: 'DP010482', name: 'Mr. Suresh Iyer', age: 63, hba1c: 8.3, status: 'HIGH_RISK', tag: 'Non-Adherence' },
            ].map((pt) => (
              <div
                key={pt.id}
                onClick={() => onSelectPatient && onSelectPatient(pt.id)}
                className="p-3 rounded-xl border border-slate-200 bg-slate-50/50 hover:bg-blue-50/50 hover:border-blue-300 transition-all cursor-pointer space-y-1.5"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono font-bold text-slate-500">{pt.id}</span>
                  <span
                    className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                      pt.status === 'CRITICAL'
                        ? 'bg-red-100 text-red-800'
                        : pt.status === 'HIGH_RISK'
                        ? 'bg-amber-100 text-amber-800'
                        : pt.status === 'MODERATE'
                        ? 'bg-blue-100 text-blue-800'
                        : 'bg-emerald-100 text-emerald-800'
                    }`}
                  >
                    {pt.tag}
                  </span>
                </div>
                <div className="text-xs font-bold text-slate-900 truncate">{pt.name}</div>
                <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono">
                  <span>Age {pt.age}</span>
                  <span className="font-bold text-slate-800">HbA1c {pt.hba1c}%</span>
                </div>
              </div>
            ))}
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-4 px-6 text-center text-xs text-slate-500 space-y-1">
        <p className="font-semibold text-slate-700">
          MIND-DM — Medication-Aware Longitudinal Diabetes Management System
        </p>
        <p>
          Statutory Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO Medical Device Rules 2017).
          All inferences observational. final diagnostic authority rests with the treating physician.
        </p>
      </footer>
    </div>
  );
};
