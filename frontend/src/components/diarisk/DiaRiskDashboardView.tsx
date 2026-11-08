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
import { OverallRiskGauge } from './OverallRiskGauge';
import { KeyRiskCardsGrid } from './KeyRiskCardsGrid';
import { DataQualityDonut } from './DataQualityDonut';
import { GlucoseTrendChart } from './GlucoseTrendChart';
import { GlucoseVariabilityCard } from './GlucoseVariabilityCard';
import { HbA1cTrendChart } from './HbA1cTrendChart';
import { MedicationHistoryTable } from './MedicationHistoryTable';
import { MedicationResponseTrend } from './MedicationResponseTrend';
import { EarlyWarningAlertsList } from './EarlyWarningAlertsList';
import { PredictedRiskTrajectory } from './PredictedRiskTrajectory';
import { RecommendedActionsCarePlan } from './RecommendedActionsCarePlan';
import { WhatIfSimulatorModal } from './WhatIfSimulatorModal';
import { MultiOrganComplicationsCard } from './MultiOrganComplicationsCard';
import { TreeShapDriversCard } from './TreeShapDriversCard';
import { ChronoGlycemicCard } from './ChronoGlycemicCard';
import { IndianDietPhenotypeCard } from './IndianDietPhenotypeCard';
import { ConsultationSoapAndHandoutModal } from './ConsultationSoapAndHandoutModal';
import { CostOptimizationCard } from './CostOptimizationCard';
import {
  Sparkles,
  Sliders,
} from 'lucide-react';

interface DiaRiskDashboardViewProps {
  onSwitchToEnterprise?: () => void;
}

export const DiaRiskDashboardView: FC<DiaRiskDashboardViewProps> = ({
  onSwitchToEnterprise,
}) => {
  const [selectedPatientId, setSelectedPatientId] = useState<string>('pat-rajesh-001');
  const [selectedDataset, setSelectedDataset] = useState<DatasetId>('SYNTH_INDIA_T2D');
  const [activeView, setActiveView] = useState<'baseline' | 'analysis'>('baseline');
  const [searchQuery, setSearchQuery] = useState('');
  const [isAnalyzed, setIsAnalyzed] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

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

  // Handle selecting a patient directly from dropdown or search
  const handleSelectPatient = (patientId: string) => {
    setSelectedPatientId(patientId);
    const pat = PATIENT_ROSTER.find((p) => p.id === patientId);
    if (pat) {
      setSelectedDataset(pat.datasetId);
    }
    setSimulatedRiskOverride(null);
  };

  // Trigger analysis pipeline
  const handleRunAnalysis = () => {
    setIsAnalyzing(true);
    setTimeout(() => {
      setIsAnalyzing(false);
      setIsAnalyzed(true);
      setActiveView('analysis');
    }, 500);
  };

  // Change view explicitly between Baseline and Analysis
  const handleChangeView = (view: 'baseline' | 'analysis') => {
    setActiveView(view);
    if (view === 'analysis') {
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
      const reductionFactor = simulatedRiskOverride / 72;
      return {
        ...p,
        simulatedRisk: Math.round(p.simulatedRisk * reductionFactor),
      };
    }
    return p;
  });

  return (
    <div className="min-h-screen bg-slate-100/80 text-slate-800 flex flex-col font-sans">
      {/* 1. DiaRisk App Header with Instant Search & Patient Switcher */}
      <DiaRiskHeader
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        onSelectPatient={handleSelectPatient}
        doctorName="Dr. Priya Sharma"
        doctorTitle="Endocrinologist"
        onSwitchToEnterprise={onSwitchToEnterprise}
      />

      {/* 2. Main Workspace Body */}
      <main className="flex-1 max-w-[1400px] w-full mx-auto p-4 md:p-6 space-y-4">
        {/* Patient Header Banner (Matching MacBook screenshot) */}
        <PatientHeaderCard profile={currentRecord.profile} />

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
          /* Step 2: Full DiaRisk AI Dashboard Unfolded (After Click) */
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

              {/* HbA1c Trend (3 cols) */}
              <div className="md:col-span-3">
                <HbA1cTrendChart history={currentRecord.hba1cHistory} />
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

            {/* ROW 4: Early Warning Alerts + Predicted Risk Over Next 30 Days + Recommended Actions */}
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

            {/* SECTION 5: "BEYOND THE IMAGE" — 7 ADVANCED CLINICAL INTELLIGENCE SUPERPOWERS */}
            <section className="bg-slate-900 text-white rounded-xl p-5 border border-slate-800 shadow-md space-y-4">
              {/* Superpowers Header & Nav */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-3">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-purple-600 to-indigo-500 flex items-center justify-center">
                    <Sparkles className="w-4 h-4 text-white" />
                  </div>
                  <div>
                    <h3 className="text-sm font-bold flex items-center gap-2">
                      <span>Advanced Clinical Intelligence (Beyond The Image)</span>
                      <span className="text-[10px] bg-purple-500/20 text-purple-300 border border-purple-400/30 px-2 py-0.5 rounded-full font-mono">
                        7 Superpowers Active
                      </span>
                    </h3>
                    <p className="text-[11px] text-slate-400">
                      Multi-organ degradation timelines, TreeSHAP attributions, digital twin simulation, and culturally adapted Indian care planning.
                    </p>
                  </div>
                </div>

                {/* Filter Pills */}
                <div className="flex flex-wrap items-center gap-1.5 text-xs">
                  {[
                    { id: 'all', label: 'All Superpowers' },
                    { id: 'organs', label: 'Time-Based Bimariyan' },
                    { id: 'shap', label: 'Why 72%? (TreeSHAP)' },
                    { id: 'chrono', label: 'Dawn Phenomenon' },
                    { id: 'diet', label: 'Indian Diet' },
                    { id: 'cost', label: 'Generic Savings' },
                  ].map((tab) => (
                    <button
                      key={tab.id}
                      onClick={() => setActiveSuperpowerTab(tab.id as any)}
                      className={`px-2.5 py-1 rounded-md text-[11px] font-semibold transition-all ${
                        activeSuperpowerTab === tab.id
                          ? 'bg-blue-600 text-white shadow-xs'
                          : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                      }`}
                    >
                      {tab.label}
                    </button>
                  ))}

                  <button
                    onClick={() => setIsWhatIfModalOpen(true)}
                    className="px-2.5 py-1 rounded-md text-[11px] font-bold bg-emerald-600 hover:bg-emerald-500 text-white flex items-center gap-1 shadow-xs transition-colors"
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
