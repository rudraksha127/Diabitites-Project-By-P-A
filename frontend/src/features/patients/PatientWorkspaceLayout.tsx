import { type FC, useState } from 'react';
import {
  Activity,
  LineChart,
  Pill,
  Sparkles,
  Users,
  Search,
  ShieldCheck,
  AlertTriangle,
  FileText,
  Heart,
  Sliders,
  Stethoscope,
} from 'lucide-react';
import type { CompletePatientDatasetRecord } from '../../components/diarisk/types';
import {
  PATIENT_RECORDS,
  PATIENT_ROSTER,
  RAJESH_KUMAR_RECORD,
} from '../../components/diarisk/mockData';
import { BaselineReportView } from '../../components/diarisk/BaselineReportView';
import { KeyRiskCardsGrid } from '../../components/diarisk/KeyRiskCardsGrid';
import { OverallRiskGauge } from '../../components/diarisk/OverallRiskGauge';
import { DataQualityDonut } from '../../components/diarisk/DataQualityDonut';
import { GlucoseTrendChart } from '../../components/diarisk/GlucoseTrendChart';
import { GlucoseVariabilityCard } from '../../components/diarisk/GlucoseVariabilityCard';
import { HbA1cTrendChart } from '../../components/diarisk/HbA1cTrendChart';
import { Hba1cTwoYearTrendChart } from '../../components/diarisk/Hba1cTwoYearTrendChart';
import { MedicationHistoryTable } from '../../components/diarisk/MedicationHistoryTable';
import { MedicationResponseTrend } from '../../components/diarisk/MedicationResponseTrend';
import { EarlyWarningAlertsList } from '../../components/diarisk/EarlyWarningAlertsList';
import { PredictedRiskTrajectory } from '../../components/diarisk/PredictedRiskTrajectory';
import { RecommendedActionsCarePlan } from '../../components/diarisk/RecommendedActionsCarePlan';
import { OrganRiskScoreCard } from '../../components/diarisk/OrganRiskScoreCard';
import { MultiOrganComplicationsCard } from '../../components/diarisk/MultiOrganComplicationsCard';
import { PersonalizedCarePlanTable } from '../../components/diarisk/PersonalizedCarePlanTable';
import { TreeShapDriversCard } from '../../components/diarisk/TreeShapDriversCard';
import { WhatIfSimulatorModal } from '../../components/diarisk/WhatIfSimulatorModal';
import { ConsultationSoapAndHandoutModal } from '../../components/diarisk/ConsultationSoapAndHandoutModal';
import { CostOptimizationCard } from '../../components/diarisk/CostOptimizationCard';
import { IndianDietPhenotypeCard } from '../../components/diarisk/IndianDietPhenotypeCard';
import { ChronoGlycemicCard } from '../../components/diarisk/ChronoGlycemicCard';
import { PatientDirectoryModal } from '../../components/diarisk/PatientDirectoryModal';
import { PatientHeaderCard } from '../../components/diarisk/PatientHeaderCard';

export type PatientSection =
  | 'overview'
  | 'health-timeline'
  | 'medication-response'
  | 'risk-prediction'
  | 'early-warnings'
  | 'data-quality'
  | 'complication-risk'
  | 'care-plan';

export interface PatientWorkspaceLayoutProps {
  currentPatientId?: string;
  initialSection?: PatientSection;
  onNavigateToWorkflow?: () => void;
  onNavigateToPatients?: () => void;
  onNavigateToDashboard?: () => void;
  onSelectPatient?: (patientId: string) => void;
}

export const PatientWorkspaceLayout: FC<PatientWorkspaceLayoutProps> = ({
  currentPatientId = 'pat-rajesh-001',
  initialSection = 'overview',
  onNavigateToWorkflow,
  onNavigateToPatients,
  onNavigateToDashboard,
  onSelectPatient,
}) => {
  const [selectedPatientId, setSelectedPatientId] = useState<string>(currentPatientId);
  const [activeSection, setActiveSection] = useState<PatientSection>(initialSection);
  const [isPatientModalOpen, setIsPatientModalOpen] = useState(false);
  const [isSoapModalOpen, setIsSoapModalOpen] = useState(false);
  const [soapModalTab, setSoapModalTab] = useState<'soap' | 'whatsapp'>('soap');
  const [isSimulatorOpen, setIsSimulatorOpen] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const patient: CompletePatientDatasetRecord =
    PATIENT_RECORDS[selectedPatientId] || RAJESH_KUMAR_RECORD;

  const handlePatientChange = (id: string) => {
    setSelectedPatientId(id);
    if (onSelectPatient) {
      onSelectPatient(id);
    }
  };

  const handleRunAnalysis = () => {
    setIsAnalyzing(true);
    setTimeout(() => {
      setIsAnalyzing(false);
    }, 800);
  };

  const SECTIONS: { id: PatientSection; title: string; icon: typeof Activity; badge?: string }[] = [
    { id: 'overview', title: '1. Overview', icon: Activity },
    { id: 'health-timeline', title: '2. Health Timeline', icon: LineChart },
    { id: 'medication-response', title: '3. Medication & Response', icon: Pill },
    { id: 'risk-prediction', title: '4. Risk Prediction', icon: Sparkles },
    {
      id: 'early-warnings',
      title: '5. Early Warnings',
      icon: AlertTriangle,
      badge: String(patient.earlyWarningAlerts.length),
    },
    {
      id: 'data-quality',
      title: '6. Data Quality',
      icon: ShieldCheck,
      badge: `${patient.dataQuality.scorePercent}%`,
    },
    { id: 'complication-risk', title: '7. Complication Risk', icon: Heart },
    { id: 'care-plan', title: '8. Care Plan', icon: FileText },
  ];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-clinical">
      {/* Top Application Context Bar */}
      <header className="bg-slate-900 text-white px-6 py-3 sticky top-0 z-40 border-b border-slate-800 shadow-sm flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <span className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center font-bold text-white shadow-xs">
              M
            </span>
            <div>
              <h1 className="text-sm font-bold tracking-tight text-white flex items-center gap-1.5">
                MIND-DM <span className="text-blue-400 font-semibold text-xs">Patient Review Workspace</span>
              </h1>
              <p className="text-[10px] text-slate-400">8-Section Longitudinal Analysis & Clinical Governance</p>
            </div>
          </div>

          <div className="hidden lg:flex items-center text-xs text-slate-400 border-l border-slate-700/60 pl-3 ml-2 gap-1.5">
            <span>Cohort ID:</span>
            <span className="font-mono text-slate-200">{patient.profile.datasetId}</span>
            <span className="mx-1 text-slate-600">/</span>
            <span>Record:</span>
            <span className="font-mono text-blue-300 font-semibold">{patient.profile.uhid}</span>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {onNavigateToDashboard && (
            <button
              onClick={onNavigateToDashboard}
              className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 transition-colors cursor-pointer"
            >
              DiaRisk View
            </button>
          )}

          {onNavigateToWorkflow && (
            <button
              onClick={onNavigateToWorkflow}
              className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-indigo-900/60 hover:bg-indigo-800 text-indigo-200 border border-indigo-700/50 transition-colors flex items-center gap-1 cursor-pointer"
            >
              <Activity className="w-3.5 h-3.5 text-indigo-400" />
              <span>Research Pipeline</span>
            </button>
          )}

          <button
            onClick={() => {
              if (onNavigateToPatients) {
                onNavigateToPatients();
              }
              setIsPatientModalOpen(true);
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-bold rounded-lg bg-blue-600 hover:bg-blue-500 text-white shadow-xs transition-colors cursor-pointer"
          >
            <Users className="w-3.5 h-3.5" />
            <span>Select Patient ({PATIENT_ROSTER.length})</span>
          </button>
        </div>
      </header>

      {/* Patient Header Identity Card */}
      <section className="bg-white border-b border-slate-200 px-6 py-3">
        <div className="max-w-7xl mx-auto space-y-3">
          <PatientHeaderCard
            profile={patient.profile}
            onOpenDirectory={() => setIsPatientModalOpen(true)}
          />

          {/* Quick Patient Switcher Ribbon */}
          <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
            <span className="text-slate-400 font-medium whitespace-nowrap text-[11px] flex items-center gap-1">
              <Search className="w-3 h-3 text-slate-400" /> Switch Patient:
            </span>
            {PATIENT_ROSTER.map((p) => {
              const isSelected = p.id === selectedPatientId;
              return (
                <button
                  key={p.id}
                  onClick={() => handlePatientChange(p.id)}
                  className={`px-2.5 py-1 rounded-md text-xs font-medium whitespace-nowrap transition-colors flex items-center gap-1.5 cursor-pointer ${
                    isSelected
                      ? 'bg-blue-600 text-white font-semibold shadow-2xs'
                      : 'bg-slate-100 hover:bg-slate-200 text-slate-700'
                  }`}
                >
                  <span>{p.name}</span>
                  <span
                    className={`text-[9px] px-1 py-0.2 rounded ${
                      isSelected ? 'bg-blue-700 text-blue-100' : 'bg-slate-200 text-slate-600'
                    }`}
                  >
                    {p.overallRiskPercent}%
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </section>

      {/* 8-Section Navigation Ribbon */}
      <nav className="bg-slate-100 border-b border-slate-200 px-6 sticky top-[57px] z-30 overflow-x-auto">
        <div className="max-w-7xl mx-auto flex items-center gap-1 py-1.5">
          {SECTIONS.map((sec) => {
            const Icon = sec.icon;
            const isActive = activeSection === sec.id;
            return (
              <button
                key={sec.id}
                onClick={() => setActiveSection(sec.id)}
                className={`px-3 py-2 text-xs font-bold rounded-lg transition-all flex items-center gap-1.5 whitespace-nowrap cursor-pointer ${
                  isActive
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/70'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-white' : 'text-slate-500'}`} />
                <span>{sec.title}</span>
                {sec.badge && (
                  <span
                    className={`ml-1 text-[10px] font-mono px-1.5 py-0.2 rounded-full ${
                      isActive ? 'bg-white/20 text-white' : 'bg-slate-200 text-slate-700'
                    }`}
                  >
                    {sec.badge}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </nav>

      {/* Dynamic Section Content Region */}
      <main className="max-w-7xl mx-auto px-6 py-6 flex-1 w-full space-y-6">
        {/* Section 1: Overview */}
        {activeSection === 'overview' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-1">
                <OverallRiskGauge risk={patient.riskOverview} />
              </div>
              <div className="lg:col-span-2">
                <KeyRiskCardsGrid indicators={patient.keyIndicators} />
              </div>
            </div>

            {/* Baseline Record Inspection */}
            <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 shadow-xs">
              <div>
                <h3 className="text-base font-bold text-slate-900">
                  Patient Medical Intake & 36-Feature Vector Baseline
                </h3>
                <p className="text-xs text-slate-500">
                  Pre-analysis longitudinal observations and verified clinical input vectors for{' '}
                  {patient.profile.name}.
                </p>
              </div>
              <BaselineReportView
                record={patient}
                onRunAnalysis={handleRunAnalysis}
                isAnalyzing={isAnalyzing}
              />
            </div>
          </div>
        )}

        {/* Section 2: Health Timeline */}
        {activeSection === 'health-timeline' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <GlucoseTrendChart points={patient.glucoseTrend14Days} />
                <Hba1cTwoYearTrendChart history={patient.hba1cTwoYearTrend || []} />
              </div>
              <div className="space-y-6">
                <GlucoseVariabilityCard variability={patient.glucoseVariability} />
                <HbA1cTrendChart history={patient.hba1cHistory} />
                <ChronoGlycemicCard chrono={patient.chronoMetrics} />
              </div>
            </div>
          </div>
        )}

        {/* Section 3: Medication & Response */}
        {activeSection === 'medication-response' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2">
                <MedicationHistoryTable medications={patient.medications} />
              </div>
              <div>
                <CostOptimizationCard cost={patient.costMetrics} />
              </div>
            </div>
            <MedicationResponseTrend
              points={patient.medicationResponseTrend.points}
              changeDateLabel={patient.medicationResponseTrend.changeDateLabel}
            />
          </div>
        )}

        {/* Section 4: Risk Prediction */}
        {activeSection === 'risk-prediction' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-1">
                <OverallRiskGauge risk={patient.riskOverview} />
              </div>
              <div className="lg:col-span-2">
                <PredictedRiskTrajectory
                  points={patient.predictedRisk30Days}
                  onOpenWhatIf={() => setIsSimulatorOpen(true)}
                />
              </div>
            </div>
            <TreeShapDriversCard drivers={patient.shapDrivers} />
          </div>
        )}

        {/* Section 5: Early Warnings */}
        {activeSection === 'early-warnings' && (
          <div className="space-y-6">
            <EarlyWarningAlertsList alerts={patient.earlyWarningAlerts} />
          </div>
        )}

        {/* Section 6: Data Quality */}
        {activeSection === 'data-quality' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <DataQualityDonut dataQuality={patient.dataQuality} />
              <IndianDietPhenotypeCard diet={patient.dietMetrics} />
            </div>
          </div>
        )}

        {/* Section 7: Complication Risk */}
        {activeSection === 'complication-risk' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {patient.organRiskScorecard && (
                <OrganRiskScoreCard scorecard={patient.organRiskScorecard} />
              )}
              <MultiOrganComplicationsCard complications={patient.organComplications} />
            </div>
          </div>
        )}

        {/* Section 8: Care Plan */}
        {activeSection === 'care-plan' && (
          <div className="space-y-6">
            <div className="flex items-center justify-end gap-2">
              <button
                onClick={() => {
                  setSoapModalTab('soap');
                  setIsSoapModalOpen(true);
                }}
                className="px-3 py-1.5 text-xs font-bold rounded-lg bg-blue-600 hover:bg-blue-500 text-white flex items-center gap-1.5 shadow-xs cursor-pointer"
              >
                <Stethoscope className="w-3.5 h-3.5" />
                <span>Generate SOAP Note</span>
              </button>
              <button
                onClick={() => setIsSimulatorOpen(true)}
                className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-purple-100 hover:bg-purple-200 text-purple-800 flex items-center gap-1.5 cursor-pointer"
              >
                <Sliders className="w-3.5 h-3.5 text-purple-700" />
                <span>What-If Simulator</span>
              </button>
            </div>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <RecommendedActionsCarePlan
                actions={patient.recommendedActions}
                onOpenSoapModal={() => {
                  setSoapModalTab('soap');
                  setIsSoapModalOpen(true);
                }}
                onOpenWhatsAppModal={() => {
                  setSoapModalTab('whatsapp');
                  setIsSoapModalOpen(true);
                }}
              />
              <PersonalizedCarePlanTable
                items={patient.carePlanChecklist || []}
                onOpenSoapNote={() => {
                  setSoapModalTab('soap');
                  setIsSoapModalOpen(true);
                }}
              />
            </div>
          </div>
        )}
      </main>

      {/* Modals */}
      <PatientDirectoryModal
        isOpen={isPatientModalOpen}
        onClose={() => setIsPatientModalOpen(false)}
        patients={PATIENT_ROSTER}
        selectedPatientId={selectedPatientId}
        onSelectPatient={handlePatientChange}
      />

      <ConsultationSoapAndHandoutModal
        isOpen={isSoapModalOpen}
        onClose={() => setIsSoapModalOpen(false)}
        record={patient}
        defaultTab={soapModalTab}
      />

      <WhatIfSimulatorModal
        isOpen={isSimulatorOpen}
        onClose={() => setIsSimulatorOpen(false)}
        onApplySimulation={(_newRisk, _simAdherence) => {
          setIsSimulatorOpen(false);
        }}
      />

      {/* Statutory Footer */}
      <footer className="bg-white border-t border-slate-200 py-3 px-6 text-center text-xs text-slate-500">
        Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017). Registered Medical Practitioner retains final clinical judgment.
      </footer>
    </div>
  );
};
