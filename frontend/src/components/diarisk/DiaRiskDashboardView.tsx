import { useState, type FC } from 'react';
import type { DatasetId, CompletePatientDatasetRecord } from './types';
import {
  DATASET_RECORDS,
  PATIENT_RECORDS,
  PATIENT_ROSTER,
  RAJESH_KUMAR_RECORD,
} from './mockData';
import { DiaRiskHeader } from './DiaRiskHeader';
import { PatientHeaderCard } from './PatientHeaderCard';
import { DatasetSelectorBar } from './DatasetSelectorBar';
import { BaselineReportView } from './BaselineReportView';
import { PatientDirectoryModal } from './PatientDirectoryModal';
import { OverallRiskGauge } from './OverallRiskGauge';
import { KeyRiskCardsGrid } from './KeyRiskCardsGrid';
import { DataQualityDonut } from './DataQualityDonut';
import { GlucoseTrendChart } from './GlucoseTrendChart';
import { GlucoseVariabilityCard } from './GlucoseVariabilityCard';
import { HbA1cTrendChart } from './HbA1cTrendChart';
import { Hba1cTwoYearTrendChart } from './Hba1cTwoYearTrendChart';
import { MedicationHistoryTable } from './MedicationHistoryTable';
import { MedicationResponseTrend } from './MedicationResponseTrend';
import { EarlyWarningAlertsList } from './EarlyWarningAlertsList';
import { PredictedRiskTrajectory } from './PredictedRiskTrajectory';
import { RecommendedActionsCarePlan } from './RecommendedActionsCarePlan';
import { OrganRiskScoreCard } from './OrganRiskScoreCard';
import { PersonalizedCarePlanTable } from './PersonalizedCarePlanTable';
import { WhatIfSimulatorModal } from './WhatIfSimulatorModal';
import { MultiOrganComplicationsCard } from './MultiOrganComplicationsCard';
import { TreeShapDriversCard } from './TreeShapDriversCard';
import { ChronoGlycemicCard } from './ChronoGlycemicCard';
import { IndianDietPhenotypeCard } from './IndianDietPhenotypeCard';
import { ConsultationSoapAndHandoutModal } from './ConsultationSoapAndHandoutModal';
import { CostOptimizationCard } from './CostOptimizationCard';
import { Sliders, Users, Cpu } from 'lucide-react';

interface DiaRiskDashboardViewProps {
  onSwitchToEnterprise?: () => void;
  onNavigateToWorkflow?: () => void;
  onNavigateToPatients?: () => void;
}

export const DiaRiskDashboardView: FC<DiaRiskDashboardViewProps> = ({
  onSwitchToEnterprise,
  onNavigateToWorkflow,
  onNavigateToPatients,
}) => {
  const [selectedPatientId, setSelectedPatientId] = useState<string>('pat-rajesh-001');
  const [selectedDataset, setSelectedDataset] = useState<DatasetId>('SYNTH_INDIA_T2D');
  const [activeView, setActiveView] = useState<'overview' | 'intelligence' | 'baseline'>('baseline');
  const [searchQuery, setSearchQuery] = useState('');
  const [isAnalyzed, setIsAnalyzed] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [inferenceStep, setInferenceStep] = useState(1);
  const [isPatientDirectoryOpen, setIsPatientDirectoryOpen] = useState(false);

  // Modals
  const [isWhatIfModalOpen, setIsWhatIfModalOpen] = useState(false);
  const [isSoapModalOpen, setIsSoapModalOpen] = useState(false);
  const [soapModalTab, setSoapModalTab] = useState<'soap' | 'whatsapp'>('soap');

  // Superpower Active Tab
  const [activeSuperpowerTab, setActiveSuperpowerTab] = useState<
    'all' | 'simulator' | 'organs' | 'shap' | 'chrono' | 'diet' | 'cost'
  >('all');

  // Dynamic simulation applied values
  const [simulatedRiskOverride, setSimulatedRiskOverride] = useState<number | null>(null);

  const currentRecord: CompletePatientDatasetRecord =
    PATIENT_RECORDS[selectedPatientId] ||
    DATASET_RECORDS[selectedDataset] ||
    RAJESH_KUMAR_RECORD;

  // Handle selecting a patient directly from dropdown, directory, or search
  const handleSelectPatient = (patientId: string) => {
    setSelectedPatientId(patientId);
    const pat = PATIENT_ROSTER.find((p) => p.id === patientId);
    if (pat) {
      setSelectedDataset(pat.datasetId);
    }
    setSimulatedRiskOverride(null);
    setIsAnalyzed(false); // Reset to show the new patient's baseline intake report first!
    setActiveView('baseline');
  };

  // Trigger analysis pipeline with animated realistic ML steps
  const handleRunAnalysis = () => {
    setIsAnalyzing(true);
    setInferenceStep(1);
    setTimeout(() => setInferenceStep(2), 120);
    setTimeout(() => setInferenceStep(3), 240);
    setTimeout(() => setInferenceStep(4), 360);
    setTimeout(() => {
      setIsAnalyzing(false);
      setIsAnalyzed(true);
      setActiveView('overview');
    }, 500);
  };

  // Change view explicitly
  const handleChangeView = (view: 'overview' | 'intelligence' | 'baseline') => {
    setActiveView(view);
    if (view === 'overview' || view === 'intelligence') {
      setIsAnalyzed(true);
    }
  };

  // Callback from What-If Modal
  const handleApplySimulation = (newRisk30d: number) => {
    setSimulatedRiskOverride(newRisk30d);
  };

  // Prepare points for 30-day forecast with simulation
  const trajectoryPoints = currentRecord.predictedRisk30Days.map((p) => {
    if (simulatedRiskOverride !== null && p.simulatedRisk !== undefined) {
      // Scale down proportionally
      const baselineRisk = currentRecord.riskOverview.overallRiskPercent || 72;
      const reductionFactor = simulatedRiskOverride / baselineRisk;
      return {
        ...p,
        simulatedRisk: Math.round(p.simulatedRisk * reductionFactor),
      };
    }
    return p;
  });

  return (
    <div className="min-h-screen bg-slate-50/70 text-slate-800 flex flex-col font-sans">
      {/* 1. DiaRisk App Header with Instant Search & Patient Switcher */}
      <DiaRiskHeader
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        onSelectPatient={handleSelectPatient}
        onOpenDirectory={() => setIsPatientDirectoryOpen(true)}
        doctorName="Dr. Priya Sharma"
        doctorTitle="Endocrinologist"
        onSwitchToEnterprise={onSwitchToEnterprise}
        onNavigateToWorkflow={onNavigateToWorkflow}
        onNavigateToPatients={onNavigateToPatients}
      />

      {/* 2. Main Workspace Body */}
      <main className="flex-1 max-w-[1360px] w-full mx-auto p-4 md:p-6 space-y-4">
        {/* Horizontal Quick Patient Switcher Ribbon */}
        <div className="bg-white rounded-xl border border-slate-200/90 shadow-2xs p-2.5 flex items-center justify-between gap-3 overflow-x-auto">
          <div className="flex items-center gap-2 shrink-0 text-slate-600 text-xs font-semibold">
            <Users className="w-4 h-4 text-blue-600" />
            <span className="hidden md:inline">Select Patient:</span>
          </div>
          <div className="flex items-center gap-2 overflow-x-auto py-0.5">
            {PATIENT_ROSTER.map((p) => {
              const isSelected = p.id === selectedPatientId;
              return (
                <button
                  key={p.id}
                  onClick={() => handleSelectPatient(p.id)}
                  className={`shrink-0 flex items-center gap-2 px-2.5 py-1.5 rounded-lg border text-xs transition-all cursor-pointer ${
                    isSelected
                      ? 'bg-blue-50 border-blue-400 text-blue-900 font-bold ring-2 ring-blue-500/20 shadow-2xs'
                      : 'bg-slate-50/70 border-slate-200 text-slate-700 hover:bg-slate-100 hover:border-slate-300'
                  }`}
                >
                  <img src={p.avatarUrl} alt={p.name} className="w-5 h-5 rounded-full object-cover shrink-0" />
                  <span className="truncate max-w-[110px]">{p.name}</span>
                  <span
                    className={`text-[9px] px-1.5 py-0.2 rounded font-bold ${
                      p.riskCategory === 'High'
                        ? 'bg-rose-100 text-rose-700'
                        : p.riskCategory === 'Moderate'
                        ? 'bg-amber-100 text-amber-700'
                        : 'bg-emerald-100 text-emerald-700'
                    }`}
                  >
                    {p.overallRiskPercent}%
                  </span>
                </button>
              );
            })}
          </div>
          <button
            onClick={() => setIsPatientDirectoryOpen(true)}
            className="shrink-0 px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs flex items-center gap-1.5 shadow-2xs transition-colors cursor-pointer"
          >
            <Users className="w-3.5 h-3.5" />
            <span>All Directory ({PATIENT_ROSTER.length})</span>
          </button>
        </div>

        {/* Patient Header Banner (Exact MacBook Screenshot Layout) */}
        <PatientHeaderCard
          profile={currentRecord.profile}
          onOpenDirectory={() => setIsPatientDirectoryOpen(true)}
        />

        {/* Dataset / Patient Selection Dropdown & Run Analysis Bar */}
        <DatasetSelectorBar
          selectedPatientId={selectedPatientId}
          onSelectPatient={handleSelectPatient}
          selectedDataset={selectedDataset}
          isAnalyzed={isAnalyzed}
          onRunAnalysis={handleRunAnalysis}
          isAnalyzing={isAnalyzing}
          activeView={activeView}
          onChangeView={handleChangeView}
          onOpenWhatIf={() => setIsWhatIfModalOpen(true)}
        />

        {/* Conditional View: Baseline Report Preview vs Full Analyzed Dashboard */}
        {activeView === 'baseline' && !isAnalyzed ? (
          /* Step 1: Baseline Data Report Preview (Before Click) */
          <BaselineReportView
            record={currentRecord}
            onRunAnalysis={handleRunAnalysis}
            isAnalyzing={isAnalyzing}
          />
        ) : (
          /* Step 2: Full DiaRisk AI Dashboard Unfolded */
          <div className="space-y-4 animate-fadeIn">
            {/* ROW 1: Overall Risk Gauge + 6 Key Risk Indicators + Data Quality Donut */}
            <section className="grid grid-cols-1 md:grid-cols-12 gap-4">
              {/* Overall Risk Gauge (3 cols) */}
              <div className="md:col-span-3">
                <OverallRiskGauge risk={currentRecord.riskOverview} />
              </div>

              {/* Key Risk Indicators (6 cols) */}
              <div className="md:col-span-6">
                <KeyRiskCardsGrid indicators={currentRecord.keyIndicators} />
              </div>

              {/* Data Quality Donut (3 cols) */}
              <div className="md:col-span-3">
                <DataQualityDonut dataQuality={currentRecord.dataQuality} />
              </div>
            </section>

            {/* ROW 2: Glucose Trend (14 Days) + Glucose Variability (TIR) + HbA1c Trend */}
            <section className="grid grid-cols-1 md:grid-cols-12 gap-4">
              {/* Glucose Trend (5 cols) */}
              <div className="md:col-span-5">
                <GlucoseTrendChart points={currentRecord.glucoseTrend14Days} />
              </div>

              {/* Glucose Variability (4 cols) */}
              <div className="md:col-span-4">
                <GlucoseVariabilityCard variability={currentRecord.glucoseVariability} />
              </div>

              {/* HbA1c Trend (3 cols) - 2-Year Area Trend (Ref 1) */}
              <div className="md:col-span-3">
                {currentRecord.hba1cTwoYearTrend ? (
                  <Hba1cTwoYearTrendChart history={currentRecord.hba1cTwoYearTrend} />
                ) : (
                  <HbA1cTrendChart history={currentRecord.hba1cHistory} />
                )}
              </div>
            </section>

            {/* ROW 3: Medication History & Response + Medication Response Trend */}
            <section className="grid grid-cols-1 md:grid-cols-12 gap-4">
              {/* Medication Table (7 cols) */}
              <div className="md:col-span-7">
                <MedicationHistoryTable medications={currentRecord.medications} />
              </div>

              {/* Medication Response Line Chart (5 cols) */}
              <div className="md:col-span-5">
                <MedicationResponseTrend
                  changeDateLabel={currentRecord.medicationResponseTrend.changeDateLabel}
                  points={currentRecord.medicationResponseTrend.points}
                />
              </div>
            </section>

            {/* ROW 4: REFERENCE 1 INTEGRATION — 3-ORGAN RISK SCORE CARD & PERSONALIZED CARE PLAN */}
            <section className="grid grid-cols-1 md:grid-cols-12 gap-4">
              {/* 3-Organ Risk Score Card (5 cols) */}
              <div className="md:col-span-5">
                <OrganRiskScoreCard
                  scorecard={
                    currentRecord.organRiskScorecard || {
                      overallSummary: 'Overall Risk Profile: Moderate. Continue current plan to reduce cardiovascular risk.',
                      scores: [
                        { name: 'Cardiovascular Risk', percentageOrStage: '12% (10-Year Risk)', level: 'Moderate', gaugePercent: 52, icon: 'heart' },
                        { name: 'Kidney Risk', percentageOrStage: 'Stage G2 (Mildly Decreased)', level: 'Low', gaugePercent: 28, icon: 'kidney' },
                        { name: 'Retinopathy Risk', percentageOrStage: 'No Apparent Retinopathy', level: 'Low', gaugePercent: 18, icon: 'eye' },
                      ],
                    }
                  }
                />
              </div>

              {/* Personalized Care Plan Checklist (7 cols) */}
              <div className="md:col-span-7">
                <PersonalizedCarePlanTable
                  items={
                    currentRecord.carePlanChecklist || [
                      { id: 'cp-1', testName: 'Eye Exam (Fundus Photography)', statusText: 'Due in 3 Months', statusType: 'due_soon', icon: 'eye' },
                      { id: 'cp-2', testName: 'Foot Exam (Comprehensive)', statusText: 'Completed', statusType: 'completed', icon: 'foot' },
                      { id: 'cp-3', testName: 'Kidney Function (eGFR)', statusText: 'eGFR Stable', statusType: 'stable', icon: 'kidney' },
                      { id: 'cp-4', testName: 'Lipid Panel (Cholesterol)', statusText: 'Due', statusType: 'due_urgent', icon: 'lipid' },
                      { id: 'cp-5', testName: 'Blood Pressure (Home Monitoring)', statusText: 'Controlled', statusType: 'controlled', icon: 'bp' },
                    ]
                  }
                  onOpenSoapNote={() => {
                    setSoapModalTab('soap');
                    setIsSoapModalOpen(true);
                  }}
                />
              </div>
            </section>

            {/* ROW 5: Early Warning Alerts + Predicted Risk Over Next 30 Days + Recommended Actions */}
            <section className="grid grid-cols-1 md:grid-cols-12 gap-4">
              {/* Alerts (3 cols) */}
              <div className="md:col-span-3">
                <EarlyWarningAlertsList alerts={currentRecord.earlyWarningAlerts} />
              </div>

              {/* Predicted Risk 30 Days (5 cols) */}
              <div className="md:col-span-5">
                <PredictedRiskTrajectory
                  points={trajectoryPoints}
                  showSimulation={true}
                  onOpenWhatIf={() => setIsWhatIfModalOpen(true)}
                />
              </div>

              {/* Care Plan Suggestions (4 cols) */}
              <div className="md:col-span-4">
                <RecommendedActionsCarePlan
                  actions={currentRecord.recommendedActions}
                  onOpenSoapModal={() => {
                    setSoapModalTab('soap');
                    setIsSoapModalOpen(true);
                  }}
                  onOpenWhatsAppModal={() => {
                    setSoapModalTab('whatsapp');
                    setIsSoapModalOpen(true);
                  }}
                />
              </div>
            </section>

            {/* SECTION 5: ADVANCED CLINICAL INTELLIGENCE (Clean Hospital-Grade Card Container) */}
            <section className="bg-white rounded-xl p-5 border border-slate-200/90 shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-4">
              {/* Section Header & View Options */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <span>Advanced Clinical Intelligence (Beyond The Image)</span>
                    <span className="text-[10px] bg-blue-50 text-blue-700 border border-blue-200 px-2 py-0.5 rounded font-mono font-bold">
                      TreeSHAP & Organ Degradation Models
                    </span>
                  </h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Multi-organ complication roadmap (Kidneys, Eyes, Heart, Nerves, Liver), TreeSHAP feature drivers, dawn surge analysis, and Indian dietary phenotype.
                  </p>
                </div>

                {/* Filter Pills */}
                <div className="flex flex-wrap items-center gap-1.5 text-xs">
                  {[
                    { id: 'all', label: 'All Modules' },
                    { id: 'organs', label: 'Organ Roadmap' },
                    { id: 'shap', label: 'TreeSHAP Drivers' },
                    { id: 'chrono', label: 'Dawn Phenomenon' },
                    { id: 'diet', label: 'Indian Diet' },
                    { id: 'cost', label: 'Generic Savings' },
                  ].map((tab) => (
                    <button
                      key={tab.id}
                      onClick={() => setActiveSuperpowerTab(tab.id as any)}
                      className={`px-2.5 py-1 rounded-md text-[11px] font-semibold transition-all ${
                        activeSuperpowerTab === tab.id
                          ? 'bg-slate-900 text-white shadow-xs'
                          : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                      }`}
                    >
                      {tab.label}
                    </button>
                  ))}

                  <button
                    onClick={() => setIsWhatIfModalOpen(true)}
                    className="px-2.5 py-1 rounded-md text-[11px] font-bold bg-blue-600 hover:bg-blue-700 text-white flex items-center gap-1 shadow-xs transition-colors"
                  >
                    <Sliders className="w-3 h-3" />
                    <span>Open What-If Simulator</span>
                  </button>
                </div>
              </div>

              {/* Superpowers Render Grid */}
              <div className="space-y-4">
                {(activeSuperpowerTab === 'all' || activeSuperpowerTab === 'organs') && (
                  <MultiOrganComplicationsCard
                    complications={currentRecord.organComplications}
                  />
                )}

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {(activeSuperpowerTab === 'all' || activeSuperpowerTab === 'shap') && (
                    <TreeShapDriversCard drivers={currentRecord.shapDrivers} />
                  )}

                  {(activeSuperpowerTab === 'all' || activeSuperpowerTab === 'chrono') && (
                    <ChronoGlycemicCard chrono={currentRecord.chronoMetrics} />
                  )}
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {(activeSuperpowerTab === 'all' || activeSuperpowerTab === 'diet') && (
                    <IndianDietPhenotypeCard diet={currentRecord.dietMetrics} />
                  )}

                  {(activeSuperpowerTab === 'all' || activeSuperpowerTab === 'cost') && (
                    <CostOptimizationCard cost={currentRecord.costMetrics} />
                  )}
                </div>
              </div>
            </section>
          </div>
        )}
      </main>

      {/* 3. What-If Simulator Modal */}
      <WhatIfSimulatorModal
        isOpen={isWhatIfModalOpen}
        onClose={() => setIsWhatIfModalOpen(false)}
        onApplySimulation={handleApplySimulation}
      />

      {/* 4. Consultation SOAP Note & WhatsApp Bilingual Handout Modal */}
      <ConsultationSoapAndHandoutModal
        isOpen={isSoapModalOpen}
        onClose={() => setIsSoapModalOpen(false)}
        record={currentRecord}
        defaultTab={soapModalTab}
      />

      {/* 5. Patient Directory & Cohort Inventory Modal */}
      <PatientDirectoryModal
        isOpen={isPatientDirectoryOpen}
        onClose={() => setIsPatientDirectoryOpen(false)}
        patients={PATIENT_ROSTER}
        selectedPatientId={selectedPatientId}
        onSelectPatient={handleSelectPatient}
      />

      {/* 6. Realistic Model Inference Progression Overlay */}
      {isAnalyzing && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/75 backdrop-blur-xs animate-fadeIn">
          <div className="bg-slate-900 text-white rounded-2xl border border-slate-700 p-6 max-w-md w-full shadow-2xl text-center space-y-4 animate-in zoom-in-95 duration-150">
            <div className="w-12 h-12 rounded-xl bg-blue-600 text-white flex items-center justify-center mx-auto shadow-lg ring-4 ring-blue-500/20">
              <Cpu className="w-6 h-6 animate-pulse" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white tracking-tight">
                Executing DiaRisk AI Model Inference
              </h3>
              <p className="text-xs text-slate-400 mt-1">
                Evaluating 36 clinical features for <strong className="text-white">{currentRecord.profile.name}</strong>
              </p>
            </div>

            {/* Pipeline Stepper */}
            <div className="space-y-2 text-left text-xs bg-slate-950/70 p-3.5 rounded-xl border border-slate-800">
              <div className={`flex items-center gap-2.5 ${inferenceStep >= 1 ? 'text-emerald-400 font-semibold' : 'text-slate-500'}`}>
                <div className={`w-2 h-2 rounded-full ${inferenceStep >= 1 ? 'bg-emerald-400' : 'bg-slate-600'}`} />
                <span>1. Loading 36 features from {currentRecord.profile.datasetName}...</span>
              </div>
              <div className={`flex items-center gap-2.5 ${inferenceStep >= 2 ? 'text-emerald-400 font-semibold' : 'text-slate-500'}`}>
                <div className={`w-2 h-2 rounded-full ${inferenceStep >= 2 ? 'bg-emerald-400' : 'bg-slate-600'}`} />
                <span>2. Calibrating probabilities via Temperature Scaling (T = 0.849)...</span>
              </div>
              <div className={`flex items-center gap-2.5 ${inferenceStep >= 3 ? 'text-emerald-400 font-semibold' : 'text-slate-500'}`}>
                <div className={`w-2 h-2 rounded-full ${inferenceStep >= 3 ? 'bg-emerald-400' : 'bg-slate-600'}`} />
                <span>3. Applying Split Conformal Bounds (α = 0.10, 90% coverage)...</span>
              </div>
              <div className={`flex items-center gap-2.5 ${inferenceStep >= 4 ? 'text-emerald-400 font-semibold' : 'text-slate-500'}`}>
                <div className={`w-2 h-2 rounded-full ${inferenceStep >= 4 ? 'bg-emerald-400' : 'bg-slate-600'}`} />
                <span>4. Projecting multi-organ risk & synthesizing care plan...</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 5. Statutory Non-Device CDS Disclaimer Footer */}
      <footer className="bg-slate-900 border-t border-slate-800 text-slate-400 py-3 px-4 text-center text-[11px] select-none">
        <p className="font-semibold text-slate-300">
          MIND-DM / DiaRisk AI • Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017)
        </p>
        <p className="text-[10px] text-slate-500 mt-0.5">
          Informational decision support only. Treat the patient, not the prediction. Attending Registered Medical Practitioner (RMP) retains 100% final medical authority.
        </p>
      </footer>
    </div>
  );
};
